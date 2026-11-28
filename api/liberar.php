<?php
// Liberação manual (cortesia ou teste): /api/liberar.php?k=CHAVE&email=...  (&tirar=1 para remover)
require __DIR__ . '/_base.php';
header('Content-Type: text/plain; charset=utf-8');
if (!hash_equals(CSD_WEBHOOK_HASH, hash('sha256', (string)($_GET['k'] ?? '')))) { http_response_code(403); exit('sem permissão'); }
$email = csd_norm($_GET['email'] ?? '');
if (!filter_var($email, FILTER_VALIDATE_EMAIL)) exit('e-mail inválido');
$l = csd_lista(); $k = hash('sha256', $email);
if (!empty($_GET['tirar'])) { if (isset($l[$k])) $l[$k]['ativo'] = false; csd_salva($l); exit('acesso removido'); }
$l[$k] = ['ativo' => true, 'em' => date('c'), 'pedido' => 'manual'];
csd_salva($l);
echo 'liberado';
