<?php
// Liberação manual (cortesia ou teste): /api/liberar.php?k=CHAVE&email=...  (&tirar=1 para remover)
// Extras: &extra=10k ou &extra=amigo libera só o extra (com &tirar=1, tira o extra).
require __DIR__ . '/_base.php';
header('Content-Type: text/plain; charset=utf-8');
if (!hash_equals(CSD_WEBHOOK_HASH, hash('sha256', (string)($_GET['k'] ?? '')))) { http_response_code(403); exit('sem permissão'); }
$email = csd_norm($_GET['email'] ?? '');
if (!filter_var($email, FILTER_VALIDATE_EMAIL)) exit('e-mail inválido');
$extra = (string)($_GET['extra'] ?? '');
if ($extra !== '' && !array_key_exists($extra, CSD_EXTRAS_PROD)) exit('extra inválido');
$tirar = !empty($_GET['tirar']);
$trava = csd_trava();
$l = csd_lista(); $k = hash('sha256', $email);
$r = $l[$k] ?? ['ativo' => false];
if ($extra !== '') { $r['extras'][$extra] = !$tirar; $msg = $tirar ? 'extra removido' : 'extra liberado'; }
elseif ($tirar) { $r['ativo'] = false; $msg = 'acesso removido'; }
else { $r['ativo'] = true; $r['em'] = date('c'); $r['pedido'] = $r['pedido'] ?? 'manual'; $msg = 'liberado'; }
$l[$k] = $r;
csd_salva($l);
csd_solta($trava);
echo $msg;
