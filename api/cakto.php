<?php
// Webhook da Cakto: compra aprovada libera, reembolso e chargeback tiram o acesso.
// Vale para o app (produto principal) e para os extras (order bump ou compra avulsa na aba Extras).
// 27/12/2026: log de toda decisão (webhook.log), alerta quando compra aprovada é ignorada
// (alertas.log), produto reconhecido por ID do produto, ID da oferta, ID do checkout ou nome,
// e liberação idempotente: quem já tem acesso não tem registro alterado.
require __DIR__ . '/_base.php';
header('Content-Type: application/json');

// Ofertas e checkouts reais da Cakto (conferidos em 27/12/2026), além dos IDs de produto em _base.php.
const CSD_OFERTAS = [
  'yxjvbna' => '',         // Correr Sem Doer (principal)
  '6864tq8' => '10k',
  'ivo9xj4' => 'amigo',
  'w3mddik' => 'tenis',
  '3b2xp4n' => 'comida',
  'weo7ycg' => 'playlist',
  '3ug3bvd' => 'semana-perdida', // Protocolo Semana Perdida (29/12/2026, vendido só nos Extras)
];
const CSD_CHECKOUTS = [
  '1385898' => '',
  '1391209' => '10k',
  '1391210' => 'amigo',
  '1457134' => 'tenis',
  '1457135' => 'comida',
  '1457136' => 'playlist',
  '1584428' => 'semana-perdida',
];

function csd_wh_log($arquivo, $o) {
  $f = CSD_DADOS . '/' . $arquivo;
  @file_put_contents($f, json_encode($o, JSON_UNESCAPED_UNICODE) . "\n", FILE_APPEND | LOCK_EX);
  // Não deixa o log crescer sem fim: acima de ~2 MB, guarda só a metade final.
  if (is_file($f) && filesize($f) > 2097152) {
    $linhas = file($f, FILE_IGNORE_NEW_LINES);
    if (is_array($linhas)) file_put_contents($f, implode("\n", array_slice($linhas, -2000)) . "\n", LOCK_EX);
  }
}

// Resolve o que foi comprado: '' = app principal, nome do extra, ou null = não reconhecido.
function csd_resolve_produto($d) {
  $prod = (string)($d['product']['id'] ?? ($d['product_id'] ?? ''));
  if ($prod === CSD_PRODUTO) return '';
  $extra = csd_extra_do_produto($prod);
  if ($extra !== '') return $extra;
  $oferta = (string)($d['offer']['id'] ?? ($d['offer_id'] ?? ''));
  if ($oferta !== '' && array_key_exists($oferta, CSD_OFERTAS)) return CSD_OFERTAS[$oferta];
  if (array_key_exists($prod, CSD_OFERTAS)) return CSD_OFERTAS[$prod];
  $checkout = (string)($d['checkout']['id'] ?? ($d['checkout_id'] ?? ''));
  if ($checkout !== '' && array_key_exists($checkout, CSD_CHECKOUTS)) return CSD_CHECKOUTS[$checkout];
  if (array_key_exists($prod, CSD_CHECKOUTS)) return CSD_CHECKOUTS[$prod];
  $nome = mb_strtolower((string)($d['product']['name'] ?? ($d['offer']['name'] ?? '')), 'UTF-8');
  if ($nome !== '' && str_contains($nome, 'correr sem doer')) {
    if (str_contains($nome, 'semana perdida')) return 'semana-perdida';
    if (str_contains($nome, 'playlist')) return 'playlist';
    if (str_contains($nome, 'tênis') || str_contains($nome, 'tenis')) return 'tenis';
    if (str_contains($nome, 'alimenta')) return 'comida';
    if (str_contains($nome, 'amigo')) return 'amigo';
    if (str_contains($nome, '10k')) return '10k';
    return '';
  }
  // Sem nenhum identificador de produto: mantém o comportamento antigo (trata como app),
  // porque o webhook já é autenticado pela chave. Com identificador desconhecido, não libera.
  if ($prod === '' && $oferta === '' && $checkout === '' && $nome === '') return '';
  return null;
}

if (!hash_equals(CSD_WEBHOOK_HASH, hash('sha256', (string)($_GET['k'] ?? '')))) {
  csd_wh_log('webhook.log', ['em' => date('c'), 'decisao' => 'recusado:chave']);
  http_response_code(403); echo '{"ok":false}'; exit;
}
$p = json_decode(file_get_contents('php://input'), true);
if (!is_array($p)) {
  csd_wh_log('webhook.log', ['em' => date('c'), 'decisao' => 'recusado:json']);
  http_response_code(400); echo '{"ok":false,"erro":"json"}'; exit;
}
$ev = (string)($p['event'] ?? ($p['data']['event'] ?? ''));
$d = $p['data'] ?? $p;
// Webhook V2 manda uma lista com todos os pedidos da cobrança (principal + order bumps).
$pedidos = (is_array($d) && isset($d[0])) ? $d : [$d];
$libera = in_array($ev, ['purchase_approved', 'smart_installment_paid', 'subscription_renewed'], true);
$tira = in_array($ev, ['refund', 'chargeback'], true);

$trava = csd_trava(); // principal e bump chegam quase juntos: um de cada vez
$l = csd_lista();
$feito = [];
foreach ($pedidos as $d) {
  if (!is_array($d)) continue;
  $email = (string)($d['customer']['email'] ?? ($d['buyer']['email'] ?? ($d['email'] ?? ($d['customer_email'] ?? ''))));
  $extra = csd_resolve_produto($d);
  $registro = [
    'em' => date('c'), 'evento' => $ev, 'pedido' => (string)($d['id'] ?? ''),
    'produto' => (string)($d['product']['id'] ?? ($d['product_id'] ?? '')),
    'oferta' => (string)($d['offer']['id'] ?? ($d['offer_id'] ?? '')),
    'email_hash' => $email !== '' ? substr(hash('sha256', csd_norm($email)), 0, 12) : '',
  ];
  if ($extra === null) {
    $feito[] = 'ignorado:produto';
    $registro['decisao'] = 'ignorado:produto';
    csd_wh_log('webhook.log', $registro);
    if ($libera) csd_wh_log('alertas.log', $registro + ['alerta' => 'compra aprovada com produto nao reconhecido']);
    continue;
  }
  if (!$email) {
    $feito[] = 'ignorado:sem email';
    $registro['decisao'] = 'ignorado:sem email';
    csd_wh_log('webhook.log', $registro);
    if ($libera) csd_wh_log('alertas.log', $registro + ['alerta' => 'compra aprovada sem email']);
    continue;
  }
  $k = hash('sha256', csd_norm($email));
  $r = $l[$k] ?? ['ativo' => false];
  if ($libera) {
    if ($extra === '') {
      if (empty($r['ativo'])) { $r['ativo'] = true; $r['em'] = date('c'); $r['pedido'] = $d['id'] ?? ''; unset($r['saiu'], $r['motivo'], $r['por']); }
      // Já ativo: não altera nada (idempotente, protege quem já comprou).
    } else {
      if (empty($r['extras'][$extra])) { $r['extras'][$extra] = true; $r['pedidos_extras'][$extra] = $d['id'] ?? ''; }
    }
  } elseif ($tira) {
    if (!isset($l[$k])) {
      $feito[] = 'ignorado:sem registro';
      $registro['decisao'] = 'ignorado:sem registro';
      csd_wh_log('webhook.log', $registro);
      continue;
    }
    if ($extra === '') { $r['ativo'] = false; $r['saiu'] = date('c'); $r['motivo'] = $ev; }
    else { $r['extras'][$extra] = false; }
  } else {
    $feito[] = 'ignorado:evento';
    $registro['decisao'] = 'ignorado:evento';
    csd_wh_log('webhook.log', $registro);
    continue;
  }
  $l[$k] = $r;
  $decisao = $extra === '' ? 'app' : $extra;
  $feito[] = $decisao;
  $registro['decisao'] = ($tira ? 'tirou:' : 'liberou:') . $decisao;
  csd_wh_log('webhook.log', $registro);
}
csd_salva($l);
csd_solta($trava);
echo json_encode(['ok' => true, 'evento' => $ev, 'feito' => $feito]);
