# DESATUALIZADO desde a entrada pelo ícone: a página /comecar/ agora só leva para /app/. Não rode: ele traria de volta os passos antigos.
"""Gera comecar/index.html: página que o comprador recebe depois da compra (e-mail da Cakto e redirecionamento)."""
import json, os
CH = json.load(open('/home/claude/motion1/rm/src/chars.json'))
joelho = CH['j_oi'].replace('<svg ', '<svg aria-hidden="true" ', 1)

compartilhar = ('<svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v12M7.5 7.5 12 3l4.5 4.5" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
                '<path d="M8 10H6.5A1.5 1.5 0 0 0 5 11.5v7A1.5 1.5 0 0 0 6.5 20h11a1.5 1.5 0 0 0 1.5-1.5v-7a1.5 1.5 0 0 0-1.5-1.5H16" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>')
pontos_v = '<svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="5" r="2" fill="currentColor"/><circle cx="12" cy="12" r="2" fill="currentColor"/><circle cx="12" cy="19" r="2" fill="currentColor"/></svg>'
pontos_h = '<svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><circle cx="5" cy="12" r="2" fill="currentColor"/><circle cx="12" cy="12" r="2" fill="currentColor"/><circle cx="19" cy="12" r="2" fill="currentColor"/></svg>'
mais = '<svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="4" width="16" height="16" rx="4" fill="none" stroke="currentColor" stroke-width="2.2"/><path d="M12 8.5v7M8.5 12h7" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>'

html = f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Bem-vindo ao Correr Sem Doer</title>
<meta name="robots" content="noindex">
<meta name="theme-color" content="#E24A15">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Sora:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>
:root{{--azul:#2547B5;--creme:#FBF8F0;--branco:#FFFDF8;--amarelo:#F6DD2B;--amarelo-claro:#FFE14A;--laranja:#E24A15;--verde:#22B35E;--areia:#F2E8D5}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{max-width:480px;margin:0 auto;font-family:'Sora',Arial,sans-serif;color:var(--azul);background:var(--creme);-webkit-font-smoothing:antialiased;font-size:17px;line-height:1.5}}
@media (min-width:481px){{html{{background:var(--azul)}}}}
.topo{{background:var(--laranja);color:var(--creme);text-align:center;padding:28px 24px 0;overflow:hidden}}
.logo{{display:inline-flex;flex-direction:column;align-items:center;font-weight:800;line-height:.84;font-size:22px}}
.logo b{{font-size:1.527em;letter-spacing:-0.065em}}
.logo span{{color:var(--amarelo-claro);margin-top:-.06em;letter-spacing:-0.065em}}
.topo h1{{margin-top:24px;font-size:31px;line-height:1.08;letter-spacing:-0.035em;font-weight:800;text-wrap:balance}}
.topo h1 em{{font-style:normal;color:var(--amarelo-claro)}}
.topo p{{margin:12px auto 0;max-width:22em;text-wrap:balance;font-weight:600;font-size:16px;line-height:1.45}}
.cena{{position:relative;height:190px;margin-top:10px}}
.cena .j{{position:absolute;left:50%;bottom:-6px;width:170px;height:198px;transform:translateX(-50%)}}
.cena .j svg{{width:100%;height:100%;overflow:visible}}
.cena .b{{position:absolute;left:calc(50% + 30px);top:4px;width:120px;transform:rotate(-6deg)}}
.cena .b svg{{width:100%;height:auto;overflow:visible}}
.wrap{{padding:28px 24px 40px}}
.btn{{display:block;text-align:center;text-decoration:none;font-weight:800;font-size:19px;letter-spacing:-0.01em;padding:18px 20px;border-radius:999px;background:var(--amarelo);color:var(--azul);border:4px solid var(--azul);box-shadow:5px 5px 0 var(--azul)}}
.btn:active{{transform:translate(3px,3px);box-shadow:2px 2px 0 var(--azul)}}
.aviso{{margin-top:14px;text-wrap:balance;font-size:14px;line-height:1.45;text-align:center;font-weight:600}}
h2{{margin-top:36px;font-size:23px;line-height:1.15;letter-spacing:-0.03em;font-weight:800;text-align:center}}
.sub{{margin-top:8px;text-wrap:balance;text-align:center;font-size:15px;font-weight:600}}
details{{margin-top:18px;background:var(--branco);border:3px solid var(--azul);border-radius:22px;box-shadow:5px 5px 0 var(--azul);overflow:hidden}}
summary{{list-style:none;cursor:pointer;display:flex;align-items:center;justify-content:space-between;gap:12px;padding:16px 20px;font-weight:800;font-size:19px;letter-spacing:-0.02em}}
summary::-webkit-details-marker{{display:none}}
summary .seta{{flex:none;width:30px;height:30px;border-radius:50%;background:var(--azul);color:var(--creme);display:grid;place-items:center;font-size:16px;transition:transform .2s}}
details[open] summary .seta{{transform:rotate(180deg)}}
ol{{list-style:none;counter-reset:p;padding:2px 20px 20px}}
li{{counter-increment:p;position:relative;padding-left:46px;margin-top:16px;font-size:16px;line-height:1.5}}
li::before{{content:counter(p);position:absolute;left:0;top:-1px;width:32px;height:32px;border-radius:50%;background:var(--laranja);color:var(--creme);font-weight:800;font-size:16px;display:grid;place-items:center}}
li b{{font-weight:800}}
.ic{{display:inline-block;width:1.25em;height:1.25em;vertical-align:-0.28em;margin:0 .1em;color:var(--azul)}}
.obs{{margin:0 20px 20px;padding:12px 14px;border-radius:14px;background:#FFF4B8;font-size:14px;line-height:1.45}}
.pronto{{margin-top:36px;background:var(--azul);color:var(--creme);border-radius:22px;padding:22px 22px 24px;text-align:center}}
.pronto h3{{font-size:21px;line-height:1.15;letter-spacing:-0.03em;font-weight:800}}
.pronto h3 em{{font-style:normal;color:var(--amarelo-claro)}}
.pronto p{{margin-top:8px;text-wrap:balance;font-size:15px;font-weight:600;line-height:1.45}}
.rodape{{margin-top:28px;text-wrap:balance;text-align:center;font-size:13px;line-height:1.5}}
</style>
<script>!function(f,b,e,v,n,t,s){{if(f.fbq)return;n=f.fbq=function(){{n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)}};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');fbq('init','1696725875376718');fbq('track','PageView');</script>
<noscript><img height="1" width="1" style="display:none" src="https://www.facebook.com/tr?id=1696725875376718&ev=PageView&noscript=1" alt=""></noscript>
</head>
<body>
<header class="topo">
  <div class="logo" role="img" aria-label="Correr Sem Doer"><b>correr</b><span>sem doer</span></div>
  <h1>Bem-vindo ao time!<br><em>Salve o app no celular.</em></h1>
  <p>Assim ele abre como um aplicativo, direto da tela inicial. Sem baixar nada na loja.</p>
  <div class="cena"><div class="j">{joelho}</div><div class="b">{CH['balao_nem']}</div></div>
</header>
<main class="wrap">
  <a class="btn" href="/app/">Abrir o app</a>
  <p class="aviso">Guarde o e-mail da compra: o link dele é o seu acesso.</p>

  <h2>Como colocar<br>na tela do celular</h2>
  <p class="sub">Leva 30 segundos. Escolha o seu celular:</p>

  <details id="iphone">
    <summary>iPhone <span class="seta">&#9662;</span></summary>
    <ol>
      <li>Toque em <b>Abrir o app</b>, aqui em cima, e entre com o e-mail da compra. Ele precisa abrir no <b>Safari</b>.</li>
      <li>Na barra do Safari, toque em <b>Compartilhar</b> {compartilhar} (o quadrado com a seta para cima). Se não aparecer, toque nos três pontinhos {pontos_h} e depois em Compartilhar.</li>
      <li>Role a lista e toque em <b>Adicionar à Tela de Início</b> {mais}.</li>
      <li>Toque em <b>Adicionar</b>, no canto de cima. Pronto: o ícone laranja do correr sem doer aparece na sua tela.</li>
      <li>Abra pelo ícone e digite o e-mail da compra. O app do ícone não lembra o que você fez no Safari, então ele pede o e-mail mais uma vez.</li>
    </ol>
    <p class="obs">Abriu dentro do Gmail ou do Instagram? Toque no ícone do Safari ou em “Abrir no navegador” antes de seguir os passos.</p>
  </details>

  <details id="android">
    <summary>Android <span class="seta">&#9662;</span></summary>
    <ol>
      <li>Toque em <b>Abrir o app</b>, aqui em cima, e entre com o e-mail da compra. Ele precisa abrir no <b>Chrome</b>.</li>
      <li>Toque nos três pontinhos {pontos_v} no canto de cima, à direita.</li>
      <li>Toque em <b>Adicionar à tela inicial</b> ou em <b>Instalar app</b>.</li>
      <li>Confirme em <b>Instalar</b> ou <b>Adicionar</b>. Pronto: o ícone laranja do correr sem doer aparece na sua tela.</li>
      <li>Abra pelo ícone e, se ele pedir, digite o e-mail da compra.</li>
    </ol>
    <p class="obs">Abriu dentro do Gmail ou do Instagram? Toque nos três pontinhos e em “Abrir no Chrome” antes de seguir os passos.</p>
  </details>

  <div class="pronto">
    <h3>Depois, é só abrir<br><em>pelo ícone.</em></h3>
    <p>O Joelho te espera lá com o primeiro treino.</p>
  </div>

  <p class="rodape">Alguma dúvida? Chama a gente no Instagram: @correrSemDoer</p>
</main>
<script>
(function(){{
  var ua = navigator.userAgent || '';
  var ios = /iPhone|iPad|iPod/i.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  var and = /Android/i.test(ua);
  if (ios) document.getElementById('iphone').open = true;
  else if (and) document.getElementById('android').open = true;
  else {{ document.getElementById('iphone').open = true; document.getElementById('android').open = true; }}
  if (and) document.querySelector('.wrap').insertBefore(document.getElementById('android'), document.getElementById('iphone'));
}})();
</script>
</body>
</html>
'''
os.makedirs('/home/claude/corrersemdoer/comecar', exist_ok=True)
open('/home/claude/corrersemdoer/comecar/index.html', 'w').write(html)
print(len(html))
