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

function uso_ignorado($m) {
  $p = CSD_DADOS . '/uso-ignorados.json';
  $r = is_file($p) ? json_decode((string)file_get_contents($p), true) : null; if (!is_array($r)) $r = [];
  $r[$m] = ($r[$m] ?? 0) + 1; $r['ultimo_' . $m] = time();
  @file_put_contents($p, json_encode($r), LOCK_EX);
}
function uso_le() { $d = is_file(CSD_USO) ? json_decode((string)file_get_contents(CSD_USO), true) : null; return is_array($d) ? $d : []; }

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
  header('Content-Type: text/plain');
  if (csd_robo_ia()) { http_response_code(204); exit; }
  $motivo = !csd_convite_ok((string)($_COOKIE['csdc'] ?? '')) ? 'sem_convite' : (csd_cookie_ok() ? 'comprador' : '');
  if ($motivo !== '') { uso_ignorado($motivo); http_response_code(204); exit; }
  $id = (string)($_POST['id'] ?? ''); $ev = (string)($_POST['ev'] ?? ''); $t = (string)($_POST['t'] ?? '');
  if (!preg_match('/^[a-z0-9]{6,32}$/', $id) || !in_array($ev, ['abre', 'vivo', 'treino'], true)) { http_response_code(400); exit; }
  $agora = time(); $dia = date('Y-m-d', $agora);
  $f = fopen(CSD_DADOS . '/uso.lock', 'c'); if ($f) flock($f, LOCK_EX);
  $d = uso_le();
  if (!isset($d[$id]) && count($d) >= 20000) { if ($f) { flock($f, LOCK_UN); fclose($f); } http_response_code(204); exit; }
  $x = $d[$id] ?? ['p' => $agora, 'u' => $agora, 'a' => 0, 'c' => 0, 'f' => 0, 'dias' => []];
  $x['u'] = $agora;
  $dd = $x['dias'][$dia] ?? [];
  if (!is_array($dd)) $dd = [];
  $dd += ['a' => 0, 'm' => 0, 'c' => 0, 'f' => 0];
  if ($ev === 'abre') { $x['a']++; $dd['a']++; }
  if ($ev === 'vivo') $dd['m']++;
  if ($ev === 'treino') { if ($t === 'forca') { $x['f']++; $dd['f']++; } else { $x['c']++; $dd['c']++; } }
  $x['dias'][$dia] = $dd;
  $ua = (string)($_SERVER['HTTP_USER_AGENT'] ?? '');
  $x['os'] = preg_match('/iPhone|iPad|iPod/i', $ua) ? 'ios' : (stripos($ua, 'Android') !== false ? 'android' : 'outro');
  if (($_POST['s'] ?? '') === '1') $x['inst'] = 1;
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
$n = ['agora' => 0, 'hoje' => 0, 'sete' => 0, 'total' => count($d), 'voltaram' => 0, 'treinaram' => 0, 'corridas' => 0, 'forca' => 0, 'inst' => 0, 'ios' => 0, 'android' => 0, 'min' => 0];
$porDia = [];
for ($i = 13; $i >= 0; $i--) $porDia[date('Y-m-d', strtotime("-$i day"))] = ['cel' => 0, 'novos' => 0, 'voltas' => 0, 'a' => 0, 'm' => 0, 'c' => 0, 'f' => 0, 'det' => 0];
foreach ($d as $x) {
  if ($agora - $x['u'] <= 150) $n['agora']++;
  if (isset($x['dias'][$hoje])) $n['hoje']++;
  foreach ($x['dias'] as $dd => $_) { if (strtotime($dd) >= strtotime('-6 day', strtotime($hoje))) { $n['sete']++; break; } }
  if (count($x['dias']) >= 2) $n['voltaram']++;
  if ($x['c'] + $x['f'] > 0) $n['treinaram']++;
  $n['corridas'] += $x['c']; $n['forca'] += $x['f'];
  if (!empty($x['inst'])) $n['inst']++;
  if (($x['os'] ?? '') === 'ios') $n['ios']++; elseif (($x['os'] ?? '') === 'android') $n['android']++;
  $prim = date('Y-m-d', $x['p']);
  foreach ($x['dias'] as $dd => $v) {
    if (is_array($v)) $n['min'] += $v['m'] ?? 0;
    if (!isset($porDia[$dd])) continue;
    $porDia[$dd]['cel']++;
    if ($dd === $prim) $porDia[$dd]['novos']++; else $porDia[$dd]['voltas']++;
    if (is_array($v)) { $porDia[$dd]['det']++; foreach (['a', 'm', 'c', 'f'] as $k) $porDia[$dd][$k] += $v[$k] ?? 0; }
  }
}
$ult = 0; foreach ($d as $x) $ult = max($ult, $x['u']);
$ig = is_file(CSD_DADOS . '/uso-ignorados.json') ? (json_decode((string)file_get_contents(CSD_DADOS . '/uso-ignorados.json'), true) ?: []) : [];
$max = max(1, max(array_column($porDia, 'cel')));
$medio = $n['total'] ? round($n['min'] / max(1, $n['total'])) : 0;
$cards = [
  ['Usando agora', $n['agora']], ['Hoje', $n['hoje']], ['Últimos 7 dias', $n['sete']], ['Total desde o início', $n['total']],
  ['Voltaram em outro dia', $n['voltaram']], ['Concluíram treino', $n['treinaram']], ['Corridas concluídas', $n['corridas']], ['Fortalecimentos', $n['forca']],
  ['Instalaram na tela inicial', $n['inst']], ['Minutos por celular', $medio],
  ['iPhone', $n['ios']], ['Android', $n['android']],
];
$js = [];
foreach ($porDia as $dd => $v) $js[] = ['d' => date('d/m', strtotime($dd)), 'sem' => ['dom', 'seg', 'ter', 'qua', 'qui', 'sex', 'sáb'][(int)date('w', strtotime($dd))]] + $v;
?><!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Uso da demonstração</title><meta name="robots" content="noindex,nofollow">
<link href="https://fonts.googleapis.com/css2?family=Sora:wght@400;600;800&display=swap" rel="stylesheet">
<style>*{box-sizing:border-box;margin:0;padding:0}body{max-width:480px;margin:0 auto;padding:40px 24px 56px;font-family:'Sora',Arial,sans-serif;background:#FBF8F0;color:#2547B5;text-align:center;-webkit-font-smoothing:antialiased}
h1{font-size:24px;line-height:1.15;letter-spacing:-0.03em;font-weight:800}.sub{margin-top:8px;font-size:13px;opacity:.7;line-height:1.5}
.g{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:28px}.c{background:#FFFDF8;border:2px solid #2547B5;border-radius:18px;padding:18px 10px}
.c b{display:block;font-size:34px;font-weight:800;letter-spacing:-0.04em;line-height:1}.c span{display:block;margin-top:8px;font-size:12px;font-weight:600;line-height:1.35}
.c.d{background:#2547B5;color:#FBF8F0}.c.d b{color:#F6DD2B}
h2{margin-top:36px;font-size:16px;font-weight:800}.bars{display:flex;align-items:flex-end;gap:5px;height:120px;margin-top:16px}
.bar{flex:1;appearance:none;border:0;background:none;padding:0;font:inherit;color:inherit;cursor:pointer;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;height:100%;font-size:10px;font-weight:600}
.bar i{display:block;width:100%;background:#E24A15;border-radius:6px 6px 2px 2px;min-height:2px}.bar em{font-style:normal;margin-top:4px;opacity:.6;padding:2px 0;border-radius:6px;width:100%}.bar.on em{opacity:1;background:#2547B5;color:#FBF8F0}.bar.on i{background:#2547B5}
.det{margin-top:18px;background:#FFFDF8;border:2px solid #2547B5;border-radius:18px;padding:18px 14px}.det h3{font-size:15px;font-weight:800}.lin{display:grid;grid-template-columns:repeat(3,1fr);gap:14px 8px;margin-top:14px}.lin.q{grid-template-columns:repeat(4,1fr);padding-top:14px;border-top:1.5px solid rgba(37,71,181,.15)}.lin b{display:block;font-size:24px;font-weight:800;line-height:1}.lin span{display:block;margin-top:5px;font-size:11px;font-weight:600}.vazio{margin-top:10px;font-size:12px;opacity:.7;line-height:1.5}
small{display:block;margin-top:36px;font-size:11px;opacity:.55;line-height:1.5}</style></head><body>
<h1>Uso da demonstração</h1><p class="sub">Só quem entra pelo link de convite.<br>Toque num dia para ver o detalhe.</p>
<div class="g"><?php foreach ($cards as $i => $c): ?><div class="c<?= $i === 0 ? ' d' : '' ?>"><b><?= (int)$c[1] ?></b><span><?= $c[0] ?></span></div><?php endforeach; ?></div>
<h2>Celulares por dia</h2>
<div class="bars"><?php $ix = 0; foreach ($porDia as $dd => $v): ?><button type="button" class="bar<?= $dd === $hoje ? ' on' : '' ?>" data-i="<?= $ix++ ?>"><?= $v['cel'] ?: '' ?><i style="height:<?= round($v['cel'] / $max * 85) ?>%"></i><em><?= date('d', strtotime($dd)) ?></em></button><?php endforeach; ?></div>
<div class="det" id="det"></div>
<script>
const D=<?= json_encode($js, JSON_UNESCAPED_UNICODE) ?>;
const det=document.getElementById('det');
function mostra(i){
  document.querySelectorAll('.bar').forEach(b=>b.classList.toggle('on',+b.dataset.i===i));
  const v=D[i]; sessionStorage.setItem('dia',i);
  let h='<h3>'+v.sem+', '+v.d+'</h3>';
  if(!v.cel){ det.innerHTML=h+'<p class="vazio">Ninguém abriu o app nesse dia.</p>'; return; }
  const g=l=>l.map(x=>'<div><b>'+x[1]+'</b><span>'+x[0]+'</span></div>').join('');
  h+='<div class="lin">'+g([['Celulares',v.cel],['Novos',v.novos],['Voltaram',v.voltas]])+'</div>';
  if(v.det) h+='<div class="lin q">'+g([['Aberturas',v.a],['Minutos',v.m],['Corridas',v.c],['Fortalec.',v.f]])+'</div>';
  if(v.det<v.cel) h+='<p class="vazio">Aberturas, minutos e treinos<br>só contam a partir de 10/12.</p>';
  det.innerHTML=h;
}
document.querySelectorAll('.bar').forEach(b=>b.addEventListener('click',()=>mostra(+b.dataset.i)));
let ini=D.length-1; try{ const s=sessionStorage.getItem('dia'); if(s!==null && D[+s]) ini=+s; }catch(e){}
mostra(ini);
setTimeout(()=>location.reload(),60000);
</script>
<small>Último sinal contado: <?= $ult ? date('d/m H:i', $ult) : 'nenhum' ?><br>Não contados (logados como comprador): <?= (int)($ig['comprador'] ?? 0) ?><?= !empty($ig['ultimo_comprador']) ? ', último ' . date('d/m H:i', $ig['ultimo_comprador']) : '' ?><br>Sem convite no celular: <?= (int)($ig['sem_convite'] ?? 0) ?><?= !empty($ig['ultimo_sem_convite']) ? ', último ' . date('d/m H:i', $ig['ultimo_sem_convite']) : '' ?></small>
<small>Cada número é um celular (anônimo), não uma pessoa.<br>Contagem iniciada em 07/12/2026.</small>
</body></html>
