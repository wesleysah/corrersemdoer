<?php
// Cópia de TESTE do app (modo bolso). Usa o mesmo login do app; progresso guardado à parte.
require dirname(__DIR__) . '/api/_base.php';
header('Cache-Control: private, no-store, no-cache, must-revalidate, max-age=0');
header('CDN-Cache-Control: no-store');
header('Vary: Cookie');
$h = file_get_contents(__DIR__ . '/index.html');
$conv = (string)($_GET['convite'] ?? ($_COOKIE['csdc'] ?? ''));
if (csd_convite_ok($conv)) { csd_entrega_app(csd_cookie_ok() ? csd_cookie_chave() : '', $h); exit; }
if (csd_cookie_ok()) { csd_entrega_app(csd_cookie_chave(), $h); exit; }
header('Location: /app/'); exit;
