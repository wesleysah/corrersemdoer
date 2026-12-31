<?php
// Manifesto do convite: o ícone na tela inicial abre o app já com o convite.
require dirname(__DIR__) . '/api/_base.php';
$c = (string)($_GET['c'] ?? '');
if (!csd_convite_ok($c)) { http_response_code(404); exit; }
header('Content-Type: application/manifest+json; charset=utf-8');
header('Cache-Control: private, no-store');
$m = json_decode(file_get_contents(__DIR__ . '/manifest.webmanifest'), true);
$m['start_url'] = '/app/?convite=' . rawurlencode($c);
unset($m['id']); // o ícone do convite continua sendo o mesmo de antes
echo json_encode($m, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
