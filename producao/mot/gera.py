import re
"""Monta a página do motion da Técnica (9:16) a partir das artes do bonequinho."""
import json, re, pathlib
ART = json.load(open('/home/claude/anim/ART_tecnica.json'))
ART = {k: re.sub(r'dur="([0-9.]+)s"', lambda m: f'dur="{float(m.group(1)) * 1.2:.3f}s"', v) for k, v in ART.items()}   # corrida 20% mais calma
cards = open('/home/claude/mot/cards.html').read()
tc = open('/home/claude/mot/tc.css').read()

DOR = ('<path d="M -22 -246 L -8 -240 L -22 -234" stroke="#2547B5" stroke-width="4.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
       '<path d="M 22 -246 L 8 -240 L 22 -234" stroke="#2547B5" stroke-width="4.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
       '<path d="M -13 -219 q 4.3 -6 8.6 0 q 4.3 6 8.6 0 q 4.3 -6 8.6 0" stroke="#2547B5" stroke-width="4" fill="none" stroke-linecap="round"/>'
       '<path d="M 46 -282 Q 58 -262 50 -254 Q 40 -250 38 -262 Q 40 -272 46 -282 Z" fill="#8CCBEF" stroke="#2547B5" stroke-width="3"/>')
def runner(k):
    svg = ART[k]
    if k in ('pesado','longo','curvado','duros','lento'):
        svg, n = re.subn(r'(<circle cx="28" cy="-224" r="8" fill="rgba\(232,96,80,0.38\)"/>)(.*?)(</g>)', lambda m: m.group(1)+DOR+m.group(3), svg, count=1, flags=re.S)
        assert n == 1, k
    svg = svg.replace('<svg ', f'<svg class="rsvg" data-k="{k}" ', 1)
    return f'<div class="rv" id="r_{k}">{svg}</div>'

VARS = ['pesado', 'certo', 'longo', 'curvado', 'duros', 'lento', 'curto', 'ofegante', 'conversa']
html = f'''<!doctype html><html><head><meta charset="utf-8"><style>
:root{{--amarelo-claro:#FFE14A;--amarelo:#F6D52E;--azul:#2547B5;--branco:#FFFDF8;--creme:#FBF8F0;--laranja-viva:#FF6B2C;--laranja:#E24A15;--verde:#22B35E;--vermelho:#EE3B2E;--noite:#14296F}}
*{{box-sizing:border-box}}
html,body{{margin:0;width:360px;height:640px;overflow:hidden;font-family:'Sora',Arial,sans-serif;-webkit-font-smoothing:antialiased;background:var(--azul)}}
#bgO{{position:absolute;inset:0;background:var(--laranja)}}
#bgA{{position:absolute;inset:0;background:radial-gradient(120% 80% at 50% 45%,#2C52C4 0%,#2547B5 55%,#1E3C9E 100%);clip-path:circle(0% at 50% 55%)}}
#linhas{{position:absolute;inset:0;opacity:0}}
#linhas i{{position:absolute;height:4px;border-radius:4px;background:rgba(251,248,240,.22)}}
#mundo{{position:absolute;inset:0}}
#cam{{position:absolute;inset:0;transform-origin:180px 350px}}
#palco{{position:absolute;left:40px;top:210px;width:280px;height:280px;border-radius:50%;background:var(--creme);border:4px solid var(--noite);box-shadow:8px 9px 0 var(--noite);transform:scale(0)}}
#runners{{position:absolute;left:45px;top:180px;width:270px;height:297px;transform-origin:50% 97%}}
.rv{{position:absolute;inset:0;opacity:0}}
.rv svg{{width:100%;height:100%;display:block;overflow:visible}}
#dor{{position:absolute;left:0;top:0;width:0;height:0}}
#dor svg{{position:absolute;left:-60px;top:-60px;width:120px;height:120px;overflow:visible}}
.badge{{position:absolute;left:262px;top:212px;width:66px;height:66px;margin:-33px 0 0 -33px;border-radius:50%;display:flex;align-items:center;justify-content:center;color:#fff;font-size:34px;font-weight:800;border:4px solid var(--noite);box-shadow:4px 5px 0 var(--noite);transform:scale(0)}}
#bx{{background:var(--vermelho)}} #bk{{background:var(--verde)}}
#dica{{position:absolute;left:0;right:0;top:118px;text-align:center;color:var(--creme);font-weight:800;font-size:34px;letter-spacing:-.04em;line-height:1.05}}
#cta{{position:absolute;left:0;right:0;top:318px;text-align:center;color:var(--creme);font-weight:600;font-size:24px;letter-spacing:-.03em;line-height:1.25;opacity:0}}
#bot{{position:absolute;left:50%;top:404px;transform:translateX(-50%) scale(0);background:var(--amarelo-claro);color:var(--noite);font-weight:800;font-size:21px;letter-spacing:-.02em;padding:15px 32px 17px;border-radius:999px;border:3px solid var(--noite);box-shadow:5px 6px 0 var(--noite);white-space:nowrap;z-index:12}}
#dica span{{display:inline-block}}
#titulo{{position:absolute;left:0;right:0;top:58px;text-align:center;color:var(--creme);font-weight:800;font-size:31px;letter-spacing:-.045em;line-height:1.12}}
#titulo .w{{display:inline-block;opacity:0}}
#titulo .k{{color:var(--amarelo-claro)}}
/* logo oficial */
.lgo{{position:absolute;left:50%;top:0;display:inline-flex;flex-direction:column;align-items:center;font-weight:800;letter-spacing:-.065em;line-height:.84;color:var(--creme);font-size:58px;padding-top:1.02em;transform-origin:50% 0}}
.lgo .a{{font-size:1.527em}} .lgo .b{{color:var(--amarelo-claro)}}
.lgo .bal{{position:absolute;top:0;left:50%;margin:0;font-size:.34em;width:7.26em;height:2.95em;padding:0 0 .08em;display:flex;align-items:center;justify-content:center;transform:translateX(calc(-50% - .49em)) rotate(-2.5deg);background:#FFFDF8;color:var(--azul);border:3px solid var(--noite);border-radius:999px;letter-spacing:-.03em;line-height:1}}
.lgo .bal:after{{content:"";position:absolute;background:#FFFDF8;left:46%;margin-left:-.34em;bottom:-.5em;width:.7em;height:.7em;border-right:3px solid var(--noite);border-bottom:3px solid var(--noite);transform:rotate(45deg)}}
.lgo .ln{{display:block}}
#cel{{position:absolute;left:50%;top:205px;width:178px;margin-left:-89px;opacity:0}}
#cel img{{width:100%;display:block;filter:drop-shadow(0 18px 26px rgba(8,20,70,.45))}}
#leque{{position:absolute;left:0;top:0;width:360px;height:640px;opacity:0}}
#leque .tc-card{{position:absolute;left:40px;top:278px;width:280px;margin:0;transform-origin:50% 50%;box-shadow:6px 7px 0 var(--noite);border-color:var(--noite)}}
{tc}
.tc-card{{background:var(--branco);border:3px solid var(--noite);border-radius:22px;padding:16px 14px 18px;color:var(--azul);font-family:'Sora',Arial,sans-serif}}
.tc-card h3{{font-size:17px;margin:0 0 12px;text-align:center;letter-spacing:-.03em}}
.tc-card .tc-frase{{text-align:center}}
#selo{{position:absolute;z-index:10;left:180px;top:256px;transform:translate(-50%,-50%) rotate(-7deg) scale(0);background:var(--amarelo-claro);color:var(--noite);font-weight:800;font-size:40px;letter-spacing:-.04em;padding:10px 26px 12px;border-radius:18px;border:4px solid var(--noite);box-shadow:6px 7px 0 var(--noite)}}
#flash{{position:absolute;inset:0;background:#fff;opacity:0;pointer-events:none}}
</style></head><body>
<div id="bgO"></div><div id="bgA"></div>
<div id="linhas">{''.join(f'<i style="top:{60+i*47}px;width:{60+(i*37)%90}px"></i>' for i in range(12))}</div>
<div id="mundo">
 <div id="titulo"><span class="w">Ninguém</span><br><span class="w">te</span> <span class="w">ensinou</span><br><span class="w k">a</span> <span class="w k">correr.</span></div>
 <div id="dica"><span>Passada</span></div>
 <div id="cam">
  <div id="palco"></div>
  <div id="runners">{''.join(runner(k) for k in VARS)}</div>
  <div id="dor"><svg viewBox="-60 -60 120 120"><g stroke="#EE3B2E" stroke-width="7" stroke-linecap="round" fill="none">
   <path d="M 0 -30 L 0 -50"/><path d="M 21 -21 L 36 -36"/><path d="M 30 0 L 50 0"/><path d="M 21 21 L 36 36"/><path d="M 0 30 L 0 50"/><path d="M -21 21 L -36 36"/><path d="M -30 0 L -50 0"/><path d="M -21 -21 L -36 -36"/></g>
   <circle r="24" fill="none" stroke="#EE3B2E" stroke-width="5" opacity=".9"/></svg></div>
  <div class="badge" id="bx">✕</div><div class="badge" id="bk">✓</div>
 </div>
 <div class="lgo" id="logo"><span class="bal">nem doeu!</span><span class="ln a">correr</span><span class="ln b">sem doer</span></div>
 <div id="cel"><img src="hoje-hero.webp"></div>
 <div id="leque">{cards}</div>
 <div id="selo">BÔNUS</div>
 <div id="cta">Do zero aos 5K,<br>sem dor no joelho.</div>
 <div id="bot">Começar hoje →</div>
</div>
<div id="flash"></div>
</body></html>'''
pathlib.Path('/home/claude/mot/p.html').write_text(html)
print('ok', len(html))
