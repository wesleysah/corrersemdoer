<?php
// Conferência automática: compara as vendas PAGAS na Cakto com a lista de liberados e abre o que faltar.
// Existe porque o aviso da Cakto pode se perder no caminho (em 26 e 27/12/2026 a proteção do Hostinger barrou dois).
// Roda só pelo agendador do servidor (cron), nunca pela web:
//   /usr/bin/php /home/USUARIO/domains/corrersemdoer.com.br/public_html/api/conferir.php
// Opções: --ensaio (mostra o que abriria, sem gravar) e --tudo (confere todas as vendas, não só as dos últimos 7 dias).
// Regras: só ABRE acesso, nunca fecha. Só abre pedido que está "paid" agora, sem reembolso nem contestação.
// Rodar de novo não muda nada. Quem foi tirado à mão continua fora. Não manda mensagem a ninguém.
// Credencial da Cakto (só leitura) em csd-dados/cakto.env, fora do repositório e da pasta pública.
if (PHP_SAPI !== 'cli') { http_response_code(404); exit; }
require __DIR__ . '/_base.php';

const CSD_DIAS = 7;            // janela normal; uma vez por dia a conferência olha todas as vendas
const CSD_LIMITE_PAGINAS = 200;

function cf_fim($codigo, $texto) { echo $texto . "\n"; exit($codigo); }
function cf_log($o) {
  $f = CSD_DADOS . '/conferencia.log';
  @file_put_contents($f, json_encode(['em' => date('c')] + $o, JSON_UNESCAPED_UNICODE) . "\n", FILE_APPEND | LOCK_EX);
  if (is_file($f) && filesize($f) > 1048576) {
    $l = file($f, FILE_IGNORE_NEW_LINES);
    if (is_array($l)) file_put_contents($f, implode("\n", array_slice($l, -2000)) . "\n", LOCK_EX);
  }
}
// Grava num arquivo novo e troca de uma vez: ninguém lê a lista pela metade.
function cf_grava($arquivo, $texto) {
  $tmp = $arquivo . '.novo';
  if (file_put_contents($tmp, $texto) !== strlen($texto)) { @unlink($tmp); return false; }
  @chmod($tmp, 0600);
  return rename($tmp, $arquivo);
}
// Lê a lista sem aceitar arquivo quebrado (uma lista vazia por engano apagaria todo mundo).
function cf_lista() {
  $f = CSD_DADOS . '/compradores.json';
  $d = is_file($f) ? json_decode((string)file_get_contents($f), true) : null;
  return is_array($d) && $d ? $d : null;
}
function cf_credencial() {
  $f = CSD_DADOS . '/cakto.env'; $c = [];
  if (is_file($f) && (fileperms($f) & 0777) !== 0600) { @chmod($f, 0600); clearstatcache(); } // só o dono lê a chave
  foreach (is_file($f) ? file($f, FILE_IGNORE_NEW_LINES) : [] as $linha) {
    if (preg_match('/^\s*(CAKTO_CLIENT_ID|CAKTO_CLIENT_SECRET)\s*=\s*(.*?)\s*$/', $linha, $m)) $c[$m[1]] = trim($m[2], " \t\"'");
  }
  $id = $c['CAKTO_CLIENT_ID'] ?? ''; $sg = $c['CAKTO_CLIENT_SECRET'] ?? '';
  return ($id === '' || $sg === '' || str_contains($id . $sg, 'COLE_AQUI')) ? null : [$id, $sg];
}
function cf_http($caminho, $token = '', $post = null) {
  $c = curl_init((getenv('CSD_CAKTO_API') ?: 'https://api.cakto.com.br') . $caminho);
  $h = ['Accept: application/json'];
  if ($token !== '') $h[] = 'Authorization: Bearer ' . $token;
  curl_setopt_array($c, [CURLOPT_RETURNTRANSFER => true, CURLOPT_CONNECTTIMEOUT => 10, CURLOPT_TIMEOUT => 30, CURLOPT_USERAGENT => 'CorrerSemDoer-Conferencia/1.0']);
  if ($post !== null) { curl_setopt($c, CURLOPT_POST, true); curl_setopt($c, CURLOPT_POSTFIELDS, http_build_query($post)); }
  curl_setopt($c, CURLOPT_HTTPHEADER, $h);
  $r = curl_exec($c); $cod = (int)curl_getinfo($c, CURLINFO_HTTP_CODE);
  $d = is_string($r) ? json_decode($r, true) : null;
  return [$cod, is_array($d) ? $d : null];
}
// O token vale 10 horas: guarda e reaproveita.
function cf_token($novo = false) {
  $f = CSD_DADOS . '/cakto-token.json';
  $cred = cf_credencial();
  if (!$cred) cf_fim(2, 'sem credencial: falta preencher csd-dados/cakto.env');
  $dono = substr(hash('sha256', $cred[0] . '|' . $cred[1]), 0, 16);
  $t = is_file($f) ? json_decode((string)file_get_contents($f), true) : null;
  if (!$novo && is_array($t) && ($t['dono'] ?? '') === $dono && ($t['ate'] ?? 0) > time() + 300) return (string)$t['token'];
  [$cod, $d] = cf_http('/public_api/token/', '', ['client_id' => $cred[0], 'client_secret' => $cred[1]]);
  if ($cod !== 200 || empty($d['access_token'])) { cf_log(['erro' => 'token', 'http' => $cod]); cf_fim(3, in_array($cod, [400, 401, 403], true) ? "a Cakto recusou a credencial (http $cod)" : "a Cakto não respondeu ao pedido de token (http $cod)"); }
  cf_grava($f, json_encode(['dono' => $dono, 'ate' => time() + (int)($d['expires_in'] ?? 3600), 'token' => $d['access_token']]));
  return (string)$d['access_token'];
}
function cf_get($caminho) {
  static $token = '';
  if ($token === '') $token = cf_token();
  [$cod, $d] = cf_http($caminho, $token);
  if ($cod === 401) { $token = cf_token(true); [$cod, $d] = cf_http($caminho, $token); }
  if ($cod !== 200 || $d === null) { cf_log(['erro' => 'consulta', 'http' => $cod]); cf_fim(4, "a Cakto não respondeu à consulta (http $cod); nada foi mudado"); }
  return $d;
}
function cf_pago($o, $prod) {
  return ($o['status'] ?? '') === 'paid' && empty($o['refundedAt']) && empty($o['chargedbackAt'])
    && (string)($o['product']['id'] ?? '') === $prod && trim((string)($o['customer']['email'] ?? '')) !== '';
}
// Diz se falta abrir: 'abrir', 'ok' (já tem) ou 'tirado' (alguém tirou à mão: não mexe).
function cf_decide($l, $k, $extra, $o) {
  $r = $l[$k] ?? null;
  $id = (string)$o['id']; $pago = strtotime((string)($o['paidAt'] ?? '')) ?: 0;
  if ($extra !== '') {
    if (csd_tem_extra($l, $k, $extra)) return 'ok';
    if (!isset($r['extras'][$extra])) return 'abrir';
    // Extra desligado: só outro pedido, diferente do que foi desligado, abre de novo.
    $antigo = (string)($r['pedidos_extras'][$extra] ?? '');
    return $antigo !== '' && $antigo !== $id ? 'abrir' : 'tirado';
  }
  if (csd_ativo($l, $k)) return 'ok';
  if ($r === null || !empty($r['ativo'])) return 'abrir';          // sem registro, ou entrou por um amigo que perdeu o acesso
  if (empty($r['pedido'])) return 'abrir';                         // só tinha registro de extra
  // Fechado pelo aviso de reembolso de OUTRA compra: se este pedido continua pago na Cakto, a pessoa tem direito.
  if (in_array($r['motivo'] ?? '', ['refund', 'chargeback'], true)) return 'abrir';
  return (string)$r['pedido'] !== $id && $pago > (strtotime((string)($r['em'] ?? '')) ?: 0) ? 'abrir' : 'tirado';
}
function cf_abre(&$l, $k, $extra, $o) {
  $r = $l[$k] ?? ['ativo' => false];
  if ($extra === '') {
    $r['ativo'] = true; $r['em'] = date('c'); $r['pedido'] = (string)$o['id'];
    unset($r['saiu'], $r['motivo'], $r['por']);
    // Pagou antes da entrada pelo ícone, mas só foi aberto agora: entra também pelo navegador, como quem comprou antes.
    $pago = strtotime((string)($o['paidAt'] ?? ''));
    if ($pago && CSD_ICONE_DESDE !== '' && $pago < strtotime(CSD_ICONE_DESDE . ' America/Fortaleza')) $r['navegador'] = true;
  } else { $r['extras'][$extra] = true; $r['pedidos_extras'][$extra] = (string)$o['id']; }
  $l[$k] = $r;
}
// Trava de segurança: quem tinha app ou extra antes tem que continuar tendo.
function cf_perdeu($antes, $depois) {
  foreach ($antes as $k => $r) {
    if (!isset($depois[$k]) || (csd_ativo($antes, $k) && !csd_ativo($depois, $k))) return true;
    foreach (($r['extras'] ?? []) as $x => $v) if ($v && empty($depois[$k]['extras'][$x])) return true;
  }
  return false;
}

$ensaio = in_array('--ensaio', $argv ?? [], true);
$uma = fopen(CSD_DADOS . '/conferencia.lock', 'c');
if (!$uma || !flock($uma, LOCK_EX | LOCK_NB)) cf_fim(0, 'outra conferência ainda está rodando');
if (!cf_credencial()) cf_fim(2, 'sem credencial: falta preencher csd-dados/cakto.env');
$lista = cf_lista();
if ($lista === null) { cf_log(['erro' => 'lista']); cf_fim(5, 'a lista de compradores não abriu; nada foi mudado'); }

$fe = CSD_DADOS . '/conferencia.json';
$estado = is_file($fe) ? (json_decode((string)file_get_contents($fe), true) ?: []) : [];
$tudo = in_array('--tudo', $argv ?? [], true) || (int)($estado['completa'] ?? 0) < time() - 86400;

// 1. Busca as vendas pagas de cada produto.
$vendas = 0; $faltam = []; $tirados = 0;
foreach (['' => CSD_PRODUTO] + CSD_EXTRAS_PROD as $extra => $prod) {
  $extra = (string)$extra;
  if ($prod === '') continue;
  $q = ['product' => $prod, 'status' => 'paid', 'limit' => 100, 'ordering' => 'paidAt'];
  if (!$tudo) $q['paidAt__gte'] = gmdate('Y-m-d\TH:i:s\Z', time() - CSD_DIAS * 86400);
  $vistos = [];
  for ($pg = 1; $pg <= CSD_LIMITE_PAGINAS; $pg++) {
    $d = cf_get('/public_api/orders/?' . http_build_query($q + ['page' => $pg]));
    foreach (($d['results'] ?? []) as $o) {
      if (isset($vistos[$o['id'] ?? '']) || !cf_pago($o, $prod)) continue;
      $vistos[$o['id']] = true; $vendas++;
      $s = cf_decide($lista, hash('sha256', csd_norm($o['customer']['email'])), $extra, $o);
      if ($s === 'abrir') $faltam[] = [$extra, $prod, (string)$o['id']];
      elseif ($s === 'tirado') $tirados++;
    }
    if (empty($d['next'])) break;
  }
}

// 2. Confirma cada pedido que falta, um por um, logo antes de abrir (pode ter sido reembolsado agora).
$certos = [];
foreach ($faltam as [$extra, $prod, $id]) {
  $o = cf_get('/public_api/orders/' . rawurlencode($id) . '/');
  if (($o['id'] ?? '') === $id && cf_pago($o, $prod)) $certos[] = [$extra, $o];
}

// 3. Abre, com a lista travada e lida de novo (o aviso da Cakto pode ter chegado no meio).
$abriu = ['app' => 0]; foreach (CSD_EXTRAS_PROD as $x => $_) $abriu[$x] = 0;
$total = 0;
if ($certos) {
  $trava = csd_trava();
  $antes = cf_lista();
  if ($antes === null) { csd_solta($trava); cf_log(['erro' => 'lista']); cf_fim(5, 'a lista de compradores não abriu; nada foi mudado'); }
  $l = $antes; $linhas = [];
  foreach ($certos as [$extra, $o]) {
    $k = hash('sha256', csd_norm($o['customer']['email']));
    if (cf_decide($l, $k, $extra, $o) !== 'abrir') continue;
    cf_abre($l, $k, $extra, $o);
    $abriu[$extra === '' ? 'app' : $extra]++; $total++;
    $linhas[] = ['abriu' => $extra === '' ? 'app' : $extra, 'pedido' => (string)$o['id'], 'email_hash' => substr($k, 0, 12)];
  }
  if ($total && !$ensaio) {
    $f = CSD_DADOS . '/compradores.json';
    if (cf_perdeu($antes, $l)) { csd_solta($trava); cf_log(['erro' => 'trava: alguém perderia acesso']); cf_fim(6, 'parei: alguém perderia acesso; nada foi mudado'); }
    if (!copy($f, CSD_DADOS . '/compradores-antes-da-conferencia.json')
      || !cf_grava($f, json_encode($l, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT))) { csd_solta($trava); cf_log(['erro' => 'gravação']); cf_fim(7, 'não consegui gravar; nada foi mudado'); }
    @chmod(CSD_DADOS . '/compradores-antes-da-conferencia.json', 0600);
    foreach ($linhas as $x) cf_log($x);
  }
  csd_solta($trava);
}

if (!$ensaio) {
  $estado['ultima'] = time(); if ($tudo) $estado['completa'] = time();
  cf_grava($fe, json_encode($estado));
  if ($tudo || $total) cf_log(['vendas' => $vendas, 'abertos' => $total, 'tirados_a_mao' => $tirados, 'completa' => $tudo]);
}
$det = implode(', ', array_map(fn($x, $n) => "$x $n", array_keys($abriu), $abriu));
cf_fim(0, ($ensaio ? 'ENSAIO ' : '') . ($tudo ? 'completa' : 'últimos ' . CSD_DIAS . ' dias') . ": $vendas vendas pagas, " . ($ensaio ? 'abriria' : 'abriu') . " $total ($det), $tirados fora de propósito");
