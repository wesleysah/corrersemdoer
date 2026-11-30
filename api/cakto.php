<?php
// Webhook da Cakto: compra aprovada libera, reembolso e chargeback tiram o acesso.
// Vale para o app (produto principal) e para os extras (order bump ou compra avulsa na aba Extras).
require __DIR__ . '/_base.php';
header('Content-Type: application/json');
if (!hash_equals(CSD_WEBHOOK_HASH, hash('sha256', (string)($_GET['k'] ?? '')))) { http_response_code(403); echo '{"ok":false}'; exit; }
$p = json_decode(file_get_contents('php://input'), true);
if (!is_array($p)) { http_response_code(400); echo '{"ok":false,"erro":"json"}'; exit; }
$ev = $p['event'] ?? ($p['data']['event'] ?? '');
$d = $p['data'] ?? $p;
// Webhook V2 manda uma lista com todos os pedidos da cobrança (principal + order bumps).
$pedidos = (is_array($d) && isset($d[0])) ? $d : [$d];

$trava = csd_trava(); // principal e bump chegam quase juntos: um de cada vez
$l = csd_lista();
$feito = [];
foreach ($pedidos as $d) {
  if (!is_array($d)) continue;
  $email = $d['customer']['email'] ?? ($d['email'] ?? '');
  $prod = $d['product']['id'] ?? '';
  $extra = csd_extra_do_produto($prod);
  if ($prod && $prod !== CSD_PRODUTO && $extra === '') { $feito[] = 'ignorado:produto'; continue; }
  if (!$email) { $feito[] = 'ignorado:sem email'; continue; }
  $k = hash('sha256', csd_norm($email));
  $r = $l[$k] ?? ['ativo' => false];
  if ($ev === 'purchase_approved') {
    if ($extra === '') { $r['ativo'] = true; $r['em'] = date('c'); $r['pedido'] = $d['id'] ?? ''; unset($r['saiu'], $r['motivo'], $r['por']); } // comprou o próprio acesso: não depende mais de quem deu
    else { $r['extras'][$extra] = true; $r['pedidos_extras'][$extra] = $d['id'] ?? ''; }
  } elseif (in_array($ev, ['refund', 'chargeback'], true)) {
    if (!isset($l[$k])) { $feito[] = 'ignorado:sem registro'; continue; }
    if ($extra === '') { $r['ativo'] = false; $r['saiu'] = date('c'); $r['motivo'] = $ev; }
    else { $r['extras'][$extra] = false; }
  } else { $feito[] = 'ignorado:evento'; continue; }
  $l[$k] = $r;
  $feito[] = $extra === '' ? 'app' : $extra;
}
csd_salva($l);
csd_solta($trava);
echo json_encode(['ok' => true, 'evento' => $ev, 'feito' => $feito]);
