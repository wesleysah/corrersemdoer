<?php
// Diagnóstico do acesso (protegido pela mesma chave do webhook).
require __DIR__ . '/_base.php';
header('Content-Type: application/json; charset=utf-8');
if (!hash_equals(CSD_WEBHOOK_HASH, hash('sha256', (string)($_GET['k'] ?? '')))) { http_response_code(403); exit('{}'); }
$f = CSD_DADOS . '/compradores.json';
$l = csd_lista();
$e = csd_norm($_GET['email'] ?? '');
$k = hash('sha256', $e);
echo json_encode([
  'dados' => CSD_DADOS, 'dir_existe' => is_dir(CSD_DADOS), 'gravavel' => is_writable(CSD_DADOS),
  'arquivo_existe' => is_file($f), 'tamanho' => is_file($f) ? filesize($f) : 0, 'modificado' => is_file($f) ? date('c', filemtime($f)) : null,
  'total' => count($l), 'ativos' => count(array_filter($l, fn($x) => !empty($x['ativo']))),
  'email_normalizado_len' => strlen($e), 'email_na_lista' => isset($l[$k]), 'email_ativo' => !empty($l[$k]['ativo'] ?? false), 'registro' => $l[$k] ?? null,
  'hashes' => array_map(fn($h) => substr($h, 0, 12), array_keys($l)),
  'falhas' => is_file(CSD_DADOS . '/tentativas.log') ? array_slice(file(CSD_DADOS . '/tentativas.log', FILE_IGNORE_NEW_LINES), -8) : [],
  'webhook_log' => is_file(CSD_DADOS . '/webhook.log') ? array_slice(file(CSD_DADOS . '/webhook.log', FILE_IGNORE_NEW_LINES), -15) : [],
  'alertas' => is_file(CSD_DADOS . '/alertas.log') ? array_slice(file(CSD_DADOS . '/alertas.log', FILE_IGNORE_NEW_LINES), -15) : [],
  'segredo_existe' => is_file(CSD_DADOS . '/segredo.txt'), 'php' => PHP_VERSION, 'dir_script' => __DIR__,
], JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES);
