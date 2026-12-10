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
  csd_entrega_app($kc, str_replace('<link rel="manifest" href="/app/manifest.webmanifest">', '<link rel="manifest" href="/app/manifest.php?c=' . rawurlencode($conv) . '">', $h));
  exit;
}
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
  $email = csd_norm($_POST['email'] ?? '');
  if ($email && csd_tem($email)) {
    setcookie('csd', csd_cookie_valor($email), ['expires' => time() + 365 * 86400, 'path' => '/', 'secure' => true, 'httponly' => true, 'samesite' => 'Lax']);
    header('Location: /app/'); exit;
  }
  $bruto = (string)($_POST['email'] ?? '');
  csd_log(['em' => date('c'), 'len_bruto' => strlen($bruto), 'len' => strlen($email), 'hash' => substr(hash('sha256', $email), 0, 12), 'nao_ascii' => preg_match('/[^\x20-\x7E]/', $bruto) ? bin2hex(preg_replace('/[\x20-\x7E]/', '', $bruto)) : '', 'ua' => substr($_SERVER['HTTP_USER_AGENT'] ?? '', 0, 120)]);
  $erro = $email ? 'Não achei esse e-mail. Use o mesmo da compra. Comprou agora? Espere 1 minuto e tente de novo.' : 'Digite o seu e-mail.';
}
if (csd_cookie_ok()) { csd_entrega_app(csd_cookie_chave()); exit; }
$v = htmlspecialchars($_POST['email'] ?? '', ENT_QUOTES);
?><!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Correr Sem Doer</title><meta name="robots" content="noindex"><meta name="theme-color" content="#E24A15">
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Correr Sem Doer">
<link rel="manifest" href="/app/manifest.webmanifest"><link rel="apple-touch-icon" href="/app/icones/icone-180.png">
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
</style></head><body>
<header class="topo"><div class="logo" role="img" aria-label="Correr Sem Doer"><b>correr</b><span>sem doer</span></div>
<h1>Bem-vindo de volta!</h1><p>Digite o e-mail que você usou na compra. É só uma vez neste celular.</p></header>
<form method="post" action="/app/">
<label for="email">Seu e-mail da compra</label>
<input id="email" name="email" type="email" inputmode="email" autocomplete="email" autocapitalize="off" required value="<?= $v ?>">
<?php if ($erro): ?><p class="erro"><?= htmlspecialchars($erro) ?></p><?php endif; ?>
<button type="submit">Entrar</button>
</form>
<p class="mais">Ainda não tem o app? <a href="/">Conheça o correr sem doer</a></p>
</body></html>
