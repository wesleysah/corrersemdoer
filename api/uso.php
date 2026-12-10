<?php
// Contador anônimo de uso da demonstração (link de convite).
// POST (do app): id aleatório do aparelho + evento (abre, vivo, treino). Só conta quem tem o cookie de convite e não é comprador.
// GET ?k=CHAVE: painel com os números.
require __DIR__ . '/_base.php';
date_default_timezone_set('America/Fortaleza');
header('Cache-Control: no-store');
header('CDN-Cache-Control: no-store');
header('X-Robots-Tag: noindex, nofollow');
define('CSD_USO', CSD_DADOS . '/uso.json');

function uso_le() { $d = is_file(CSD_USO) ? json_decode((string)file_get_contents(CSD_USO), true) : null; return is_array($d) ? $d : []; }

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
  header('Content-Type: text/plain');
  if (csd_robo_ia()) { http_response_code(204); exit; }
  if (!csd_convite_ok((string)($_COOKIE['csdc'] ?? '')) || csd_cookie_ok()) { http_response_code(204); exit; }
  $id = (string)($_POST['id'] ?? ''); $ev = (string)($_POST['ev'] ?? ''); $t = (string)($_POST['t'] ?? '');
  if (!preg_match('/^[a-z0-9]{6,32}$/', $id) || !in_array($ev, ['abre', 'vivo', 'treino'], true)) { http_response_code(400); exit; }
  $agora = time(); $dia = date('Y-m-d', $agora);
  $f = fopen(CSD_DADOS . '/uso.lock', 'c'); if ($f) flock($f, LOCK_EX);
  $d = uso_le();
  if (!isset($d[$id]) && count($d) >= 20000) { if ($f) { flock($f, LOCK_UN); fclose($f); } http_response_code(204); exit; }
  $x = $d[$id] ?? ['p' => $agora, 'u' => $agora, 'a' => 0, 'c' => 0, 'f' => 0, 'dias' => []];
  $x['u'] = $agora;
  $x['dias'][$dia] = 1;
  if ($ev === 'abre') $x['a']++;
  if ($ev === 'treino') { if ($t === 'forca') $x['f']++; else $x['c']++; }
  $d[$id] = $x;
  file_put_contents(CSD_USO . '.tmp', json_encode($d), LOCK_EX); rename(CSD_USO . '.tmp', CSD_USO);
  if ($f) { flock($f, LOCK_UN); fclose($f); }
  http_response_code(204); exit;
}

// Painel
$hk = hash('sha256', (string)($_GET['k'] ?? ''));
if (!hash_equals(CSD_PAINEL_HASH, $hk) && !hash_equals(CSD_PAINEL_HASH2, $hk)) { http_response_code(404); exit; }
header('Content-Type: text/html; charset=utf-8');
$d = uso_le(); $agora = time(); $hoje = date('Y-m-d');
$n = ['agora' => 0, 'hoje' => 0, 'sete' => 0, 'total' => count($d), 'voltaram' => 0, 'treinaram' => 0, 'corridas' => 0, 'forca' => 0, 'aberturas' => 0];
$porDia = [];
for ($i = 13; $i >= 0; $i--) $porDia[date('Y-m-d', strtotime("-$i day"))] = 0;
foreach ($d as $x) {
  if ($agora - $x['u'] <= 150) $n['agora']++;
  if (isset($x['dias'][$hoje])) $n['hoje']++;
  foreach ($x['dias'] as $dd => $_) { if (strtotime($dd) >= strtotime('-6 day', strtotime($hoje))) { $n['sete']++; break; } }
  if (count($x['dias']) >= 2) $n['voltaram']++;
  if ($x['c'] + $x['f'] > 0) $n['treinaram']++;
  $n['corridas'] += $x['c']; $n['forca'] += $x['f']; $n['aberturas'] += $x['a'];
  foreach ($x['dias'] as $dd => $_) if (isset($porDia[$dd])) $porDia[$dd]++;
}
$max = max(1, max($porDia));
$cards = [
  ['Usando agora', $n['agora']], ['Hoje', $n['hoje']], ['Últimos 7 dias', $n['sete']], ['Total desde o início', $n['total']],
  ['Voltaram em outro dia', $n['voltaram']], ['Concluíram treino', $n['treinaram']], ['Corridas concluídas', $n['corridas']], ['Fortalecimentos', $n['forca']],
];
?><!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Uso da demonstração</title><meta name="robots" content="noindex,nofollow"><meta http-equiv="refresh" content="60">
<link href="https://fonts.googleapis.com/css2?family=Sora:wght@400;600;800&display=swap" rel="stylesheet">
<style>*{box-sizing:border-box;margin:0;padding:0}body{max-width:480px;margin:0 auto;padding:40px 24px 56px;font-family:'Sora',Arial,sans-serif;background:#FBF8F0;color:#2547B5;text-align:center;-webkit-font-smoothing:antialiased}
h1{font-size:24px;line-height:1.15;letter-spacing:-0.03em;font-weight:800}.sub{margin-top:8px;font-size:13px;opacity:.7;line-height:1.5}
.g{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:28px}.c{background:#FFFDF8;border:2px solid #2547B5;border-radius:18px;padding:18px 10px}
.c b{display:block;font-size:34px;font-weight:800;letter-spacing:-0.04em;line-height:1}.c span{display:block;margin-top:8px;font-size:12px;font-weight:600;line-height:1.35}
.c.d{background:#2547B5;color:#FBF8F0}.c.d b{color:#F6DD2B}
h2{margin-top:36px;font-size:16px;font-weight:800}.bars{display:flex;align-items:flex-end;gap:5px;height:120px;margin-top:16px}
.bar{flex:1;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;height:100%;font-size:10px;font-weight:600}
.bar i{display:block;width:100%;background:#E24A15;border-radius:6px 6px 2px 2px;min-height:2px}.bar em{font-style:normal;margin-top:4px;opacity:.6}
small{display:block;margin-top:36px;font-size:11px;opacity:.55;line-height:1.5}</style></head><body>
<h1>Uso da demonstração</h1><p class="sub">Só quem entra pelo link de convite.<br>Atualiza sozinho a cada minuto.</p>
<div class="g"><?php foreach ($cards as $i => $c): ?><div class="c<?= $i === 0 ? ' d' : '' ?>"><b><?= (int)$c[1] ?></b><span><?= $c[0] ?></span></div><?php endforeach; ?></div>
<h2>Celulares por dia</h2>
<div class="bars"><?php foreach ($porDia as $dd => $v): ?><div class="bar"><?= $v ?: '' ?><i style="height:<?= round($v / $max * 85) ?>%"></i><em><?= date('d', strtotime($dd)) ?></em></div><?php endforeach; ?></div>
<small>Cada número é um celular (anônimo), não uma pessoa.<br>Contagem iniciada em 07/12/2026.</small>
</body></html>
