<?php
// Porta do app: só entrega o app para quem comprou.
require dirname(__DIR__) . '/api/_base.php';
header('Cache-Control: private, no-store, no-cache, must-revalidate, max-age=0');
header('CDN-Cache-Control: no-store');
header('Vary: Cookie');
function csd_tela($titulo, $texto, $botao = '', $link = '', $extra = '') {
  ?><!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Correr Sem Doer</title><meta name="robots" content="noindex,nofollow,noarchive,noai,noimageai"><meta name="theme-color" content="#2547B5">
<link href="https://fonts.googleapis.com/css2?family=Sora:wght@400;600;800&display=swap" rel="stylesheet">
<style>*{box-sizing:border-box;margin:0;padding:0}body{min-height:100vh;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:48px 32px;font-family:'Sora',Arial,sans-serif;background:#2547B5;color:#FBF8F0;-webkit-font-smoothing:antialiased}
.logo{display:inline-flex;flex-direction:column;align-items:center;font-weight:800;line-height:.84;font-size:20px}.logo b{font-size:1.527em;letter-spacing:-0.065em}.logo span{color:#FFE14A;margin-top:-.06em;letter-spacing:-0.065em}
h1{margin-top:44px;font-size:28px;line-height:1.12;letter-spacing:-0.035em;font-weight:800;max-width:15em}p{margin-top:14px;font-size:16px;line-height:1.5;font-weight:400;opacity:.9;max-width:22em}
a.b{display:inline-block;margin-top:34px;font:800 18px 'Sora',Arial,sans-serif;color:#2547B5;padding:17px 34px;border-radius:999px;background:#F6DD2B;text-decoration:none}
p.n{margin-top:8px;font-size:13px;opacity:.7}a.e{margin-top:22px;font-size:14px;font-weight:600;color:#FBF8F0;opacity:.85;text-underline-offset:3px}small{margin-top:48px;font-size:12px;opacity:.6;line-height:1.5}</style></head><body>
<div class="logo" role="img" aria-label="Correr Sem Doer"><b>correr</b><span>sem doer</span></div>
<h1><?= $titulo ?></h1><p><?= $texto ?></p>
<?php if ($botao): ?><a class="b" href="<?= htmlspecialchars($link, ENT_QUOTES) ?>"><?= $botao ?></a><?php endif; ?>
<?php if ($extra): ?><a class="e" href="/app/?entrar=1"><?= $extra ?></a><p class="n">Entre por aqui pra manter<br>seu progresso.</p><?php endif; ?>
<small>© 2026 Correr Sem Doer.<br>Todos os direitos reservados.</small>
</body></html><?php
}
// Robôs e agentes de IA não recebem o app.
if (csd_robo_ia()) {
  http_response_code(403); header('X-Robots-Tag: noindex, nofollow, noarchive, noai');
  csd_tela('Conteúdo protegido', 'Este app é exclusivo para alunos do Correr Sem Doer.<br>Cópia e reprodução não são permitidas.');
  exit;
}
$erro = '';
// Convite: /app/?convite=CODIGO libera sem e-mail (para testes). Guarda o código num cookie.
$conv = (string)($_GET['convite'] ?? ($_COOKIE['csdc'] ?? ''));
if (csd_convite_ok($conv) && csd_demo_acabou() && !csd_cookie_ok() && $_SERVER['REQUEST_METHOD'] !== 'POST' && !isset($_GET['entrar'])) {
  csd_tela('Sua demonstração<br>terminou', 'Gostou de correr com o Joelho?<br>Garanta seu acesso e continue.', 'Quero o meu', CSD_DEMO_LINK, 'Já comprei: entrar com o e-mail');
  exit;
}
if (csd_convite_ok($conv) && !csd_demo_acabou()) {
  if (isset($_GET['convite'])) setcookie('csdc', $conv, ['expires' => time() + 365 * 86400, 'path' => '/', 'secure' => true, 'httponly' => true, 'samesite' => 'Lax']);
  $h = file_get_contents(__DIR__ . '/index.html');
  // Entrou também com e-mail? Mostra os extras de verdade desse e-mail.
  $kc = csd_cookie_ok() ? csd_cookie_chave() : '';
  if ($kc === '') $h = str_replace('</head>', '<script>window.CSD_DEMO=1;</script></head>', $h);
  csd_entrega_app($kc, str_replace('<link rel="manifest" href="/app/manifest.webmanifest?v=2">', '<link rel="manifest" href="/app/manifest.php?c=' . rawurlencode($conv) . '">', $h));
  exit;
}
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
  $email = csd_norm($_POST['email'] ?? '');
  if ($email && csd_tem($email)) {
    // Só para saber onde a pessoa trava: quando digitou o e-mail certo e se foi pelo ícone. Sem o e-mail, só o código dele.
    @file_put_contents(CSD_DADOS . '/entradas.log', json_encode(['em' => date('c'), 'hash' => substr(hash('sha256', $email), 0, 12), 'icone' => ($_POST['ic'] ?? '') === '1', 'ua' => substr($_SERVER['HTTP_USER_AGENT'] ?? '', 0, 120)], JSON_UNESCAPED_SLASHES) . "\n", FILE_APPEND | LOCK_EX);
    setcookie('csd', csd_cookie_valor($email), ['expires' => time() + 365 * 86400, 'path' => '/', 'secure' => true, 'httponly' => true, 'samesite' => 'Lax']);
    header('Location: /app/'); exit;
  }
  $bruto = (string)($_POST['email'] ?? '');
  csd_log(['em' => date('c'), 'len_bruto' => strlen($bruto), 'len' => strlen($email), 'hash' => substr(hash('sha256', $email), 0, 12), 'nao_ascii' => preg_match('/[^\x20-\x7E]/', $bruto) ? bin2hex(preg_replace('/[\x20-\x7E]/', '', $bruto)) : '', 'ua' => substr($_SERVER['HTTP_USER_AGENT'] ?? '', 0, 120)]);
  $erro = $email ? 'Não achei esse e-mail. Use o mesmo da compra. Comprou agora? Espere 1 minuto e tente de novo.' : 'Digite o seu e-mail.';
}
$ligada = CSD_ICONE_DESDE !== ''; // entrada pelo ícone no ar
$novo = false; // comprou depois da mudança: só pelo ícone
if (csd_cookie_ok()) {
  $k = csd_cookie_chave();
  $novo = !csd_livre_do_icone(csd_lista(), $k);
  // ?entrada=1: o próprio app mandou de volta, porque foi aberto fora do ícone por quem é novo e ainda não tem treino guardado
  if (!$novo || !isset($_GET['entrada'])) { csd_entrega_app($k, null, $novo); exit; }
}
$fora = $ligada && $_SERVER['REQUEST_METHOD'] !== 'POST';
$v = htmlspecialchars($_POST['email'] ?? '', ENT_QUOTES);
?><!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Correr Sem Doer</title><meta name="robots" content="noindex"><meta name="theme-color" content="#E24A15">
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Correr Sem Doer">
<link rel="manifest" href="/app/manifest.webmanifest?v=2"><link rel="apple-touch-icon" href="/app/icones/icone-180.png">
<link href="https://fonts.googleapis.com/css2?family=Sora:wght@400;600;800&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{max-width:480px;margin:0 auto;min-height:100vh;font-family:'Sora',Arial,sans-serif;color:#2547B5;background:#FBF8F0;-webkit-font-smoothing:antialiased}
.topo{background:#E24A15;color:#FBF8F0;text-align:center;padding:40px 24px 36px}
.logo{display:inline-flex;flex-direction:column;align-items:center;font-weight:800;line-height:.84;font-size:24px}
.logo b{font-size:1.527em;letter-spacing:-0.065em}.logo span{color:#FFE14A;margin-top:-.06em;letter-spacing:-0.065em}
h1{margin-top:26px;font-size:29px;line-height:1.1;letter-spacing:-0.035em;font-weight:800;text-wrap:balance}
.topo p{margin-top:10px;font-size:16px;font-weight:600;line-height:1.45;text-wrap:balance}
form{padding:30px 24px}
label{display:block;font-weight:800;font-size:16px;margin-bottom:10px}
input{width:100%;font:600 18px 'Sora',Arial,sans-serif;color:#2547B5;padding:16px 18px;border:3px solid #2547B5;border-radius:16px;background:#FFFDF8;outline:none}
button{margin-top:18px;width:100%;font:800 19px 'Sora',Arial,sans-serif;color:#2547B5;padding:17px;border-radius:999px;background:#F6DD2B;border:4px solid #2547B5;box-shadow:5px 5px 0 #2547B5}
.erro{margin-top:14px;padding:12px 14px;border-radius:14px;background:#FFE0DC;color:#B4261B;font-size:14px;font-weight:600;line-height:1.45}
.mais{padding:0 24px 40px;text-align:center;font-size:14px;line-height:1.5;text-wrap:balance}
.mais a{color:#2547B5;font-weight:800}
<?php if ($ligada): ?>
html{background:#FBF8F0}
.topo{padding-top:calc(36px + env(safe-area-inset-top));padding-bottom:32px}.topo p{margin-inline:auto;max-width:22em}
.comj{padding-bottom:0;overflow:hidden}.comj svg:not(svg svg){display:block;width:min(272px,76%);margin:14px auto -4px}
.wrap{padding:26px 28px calc(40px + env(safe-area-inset-bottom))}
.nq{white-space:nowrap}
.bt{display:block;width:100%;margin:0;text-align:center;text-decoration:none;font:800 18px/1.2 'Sora',Arial,sans-serif;letter-spacing:-.01em;color:#2547B5;padding:17px 18px;border-radius:999px;background:#F6DD2B;border:4px solid #2547B5;box-shadow:5px 5px 0 #2547B5;cursor:pointer}
.bt:active{transform:translate(3px,3px);box-shadow:2px 2px 0 #2547B5}.bt+.bt,.bt.esp{margin-top:20px}
.bt.leve{background:#FFFDF8;font-size:16px;padding:14px 18px;border-width:3px;box-shadow:4px 4px 0 #2547B5}
.nota{margin:22px 0;padding:14px 16px;border-radius:16px;background:#FFF4B8;font-size:14.5px;line-height:1.5;font-weight:400;text-wrap:balance}
.ou{margin:22px 0 0;text-align:center;font-size:15px;line-height:1.45;font-weight:600}.ou+.ps{margin-top:16px}
.ps{list-style:none;display:grid;gap:14px}
.pp{display:flex;gap:12px;align-items:center;background:#FFFDF8;border:3px solid #2547B5;border-radius:20px;box-shadow:4px 4px 0 #2547B5;padding:14px}
.pp .n{flex:none;width:32px;height:32px;border-radius:50%;background:#E24A15;color:#FBF8F0;display:grid;place-items:center;font-weight:800;font-size:16px}
.pp .tx{flex:1;min-width:0}.pp b{display:block;font-size:16px;line-height:1.25;letter-spacing:-.015em;font-weight:800;text-wrap:balance}
.pp b em{font-style:normal;color:#C93D0E}.pp small{display:block;margin-top:5px;font-size:14px;line-height:1.4;color:#34479A;text-wrap:pretty}
.pp .ic{flex:none;min-width:44px;display:grid;place-items:center}.pp .ic svg{width:36px;height:36px}.pp .ic img{width:46px;height:46px;border-radius:11px;display:block}
.pp .ic i{font-style:normal;font-size:13px;font-weight:800;color:#0A7AFF;border:2.5px solid #0A7AFF;border-radius:999px;padding:6px 10px}
.pp.ok{background:#E3F6EA}.pp.ok .n{background:#1B7F43}
.lk{display:block;width:100%;margin:20px 0 0;padding:12px 8px;background:none;border:0;box-shadow:none;border-radius:12px;font:700 15.5px/1.3 'Sora',Arial,sans-serif;color:#2547B5;text-decoration:underline;text-underline-offset:4px;cursor:pointer}
.lk+.lk{margin-top:2px}.bt:focus-visible,.lk:focus-visible{outline:3px solid #E24A15;outline-offset:3px}
.qr{display:block;width:200px;height:200px;margin:6px auto 28px}
.fora #form{display:none}html:not(.fora) #tela{display:none}
<?php endif; ?>
</style>
<?php if ($ligada): ?>
<script src="/app/entrada.js?v=2"></script>
<script>
/* Fora do ícone, a pessoa vê primeiro como abrir no navegador e pôr o ícone. O e-mail só aparece no ícone,
   para quem já tem treino neste aparelho e depois de uma tentativa com erro. A saída "Eu já usava o app antes"
   saiu em 01/01/2027, a pedido do dono: confundia quem tinha acabado de comprar. */
{const E=CsdEntrada;
 if(E.noIcone()&&E.q.has('entrada'))location.replace('/app/');
 else if(<?= $fora ? 'true' : 'false' ?>&&!E.noIcone()&&!E.temDados())document.documentElement.classList.add('fora');}
</script>
<?php endif; ?>
</head><body>
<?php if ($ligada): ?><div id="tela"></div><?php endif; ?>
<div id="form">
<header class="topo"><div class="logo" role="img" aria-label="Correr Sem Doer"><b>correr</b><span>sem doer</span></div>
<?php if ($ligada): ?><h1>Agora é só<br>o seu e-mail</h1><p>O mesmo que você usou na compra.<br>É só uma vez neste celular.</p></header>
<?php else: ?><h1>Bem-vindo de volta!</h1><p>Digite o e-mail que você usou na compra. É só uma vez neste celular.</p></header>
<?php endif; ?>
<form method="post" action="/app/">
<label for="email">Seu e-mail da compra</label>
<input id="email" name="email" type="email" inputmode="email" autocomplete="email" autocapitalize="off" required value="<?= $v ?>">
<?php if ($erro): ?><p class="erro"><?= htmlspecialchars($erro) ?></p><?php endif; ?>
<input type="hidden" name="ic" id="ic" value="0">
<button type="submit">Entrar</button>
</form>
<p class="mais">Ainda não tem o app? <a href="/">Conheça o correr sem doer</a></p>
</div>
<?php if ($ligada): ?>
<script>
document.getElementById('ic').value=CsdEntrada.noIcone()?'1':'0';
if(document.documentElement.classList.contains('fora'))CsdEntrada.telas.monta({el:document.getElementById('tela'),url:location.origin+'/app/',qr:'/app/qr-entrada.svg?v=1',
 topo:document.querySelector('#form .logo').outerHTML,joelho:<?= json_encode((string)@file_get_contents(__DIR__ . '/joelho-oi.svg'), JSON_HEX_TAG | JSON_UNESCAPED_UNICODE) ?>,
 jaUsava:false,aoForm(){document.documentElement.classList.remove('fora');scrollTo(0,0)}});
</script>
<?php endif; ?>
</body></html>
