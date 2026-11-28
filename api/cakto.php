<?php
// Webhook da Cakto: compra aprovada libera, reembolso e chargeback tiram o acesso.
require __DIR__ . '/_base.php';
header('Content-Type: application/json');
if (!hash_equals(CSD_WEBHOOK_HASH, hash('sha256', (string)($_GET['k'] ?? '')))) { http_response_code(403); echo '{"ok":false}'; exit; }
$p = json_decode(file_get_contents('php://input'), true);
if (!is_array($p)) { http_response_code(400); echo '{"ok":false,"erro":"json"}'; exit; }
$ev = $p['event'] ?? ($p['data']['event'] ?? '');
$d = $p['data'] ?? $p;
$email = $d['customer']['email'] ?? ($d['email'] ?? '');
$prod = $d['product']['id'] ?? '';
if ($prod && $prod !== CSD_PRODUTO) { echo '{"ok":true,"ignorado":"produto"}'; exit; }
if (!$email) { echo '{"ok":true,"ignorado":"sem email"}'; exit; }
$k = hash('sha256', csd_norm($email));
$l = csd_lista();
if ($ev === 'purchase_approved') { $l[$k] = ['ativo' => true, 'em' => date('c'), 'pedido' => $d['id'] ?? '']; }
elseif (in_array($ev, ['refund', 'chargeback'], true)) { if (isset($l[$k])) { $l[$k]['ativo'] = false; $l[$k]['saiu'] = date('c'); $l[$k]['motivo'] = $ev; } }
else { echo '{"ok":true,"ignorado":"evento"}'; exit; }
csd_salva($l);
echo json_encode(['ok' => true, 'evento' => $ev]);
