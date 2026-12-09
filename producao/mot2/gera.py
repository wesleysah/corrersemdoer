import json, re, pathlib
ART = json.load(open('/home/claude/anim/ART_tecnica.json'))
ART = {k: re.sub(r'dur="([0-9.]+)s"', lambda m: f'dur="{float(m.group(1)) * 1.25:.3f}s"', v) for k, v in ART.items()}   # passada 25% mais calma
LAB={'Pé lá na frente':'Pé lá<br>na frente','Pé embaixo do corpo':'Pé embaixo<br>do corpo','Curvado':'Tronco<br>curvado','Corpo alto':'Tronco<br>reto',
 'Batendo forte':'Batendo<br>forte','Pisada leve':'Pisada<br>leve','Duros, cruzando o corpo':'Braço<br>duro','Cotovelo dobrado, ombro solto':'Braço<br>solto',
 'Passos lentos e pesados':'Passos<br>lentos','Curtos e rápidos':'Curtos<br>e rápidos','Sem fôlego pra falar':'Sem fôlego<br>pra falar','Dá pra conversar':'Dá pra<br>conversar'}
def rot(h):
    for a,b in LAB.items(): h=h.replace('tc-lab">'+a+'<','tc-lab">'+b+'<')
    return h
cards = rot(open('cards6.html').read()).split('\n')
cards = [c.replace('<article class="tc-card', f'<article data-i="{i+1}" class="item tc-card', 1) for i, c in enumerate(cards) if c.strip()]
tc = open('tc.css').read()
leque = rot(open('cards.html').read()).replace('class="tc-card', 'class="lq tc-card')
certo = ART['certo'].replace('<svg ', '<svg id="rIntro" ', 1)

html = f'''<!doctype html><html><head><meta charset="utf-8"><style>
:root{{--amarelo-claro:#FFE14A;--azul:#2547B5;--branco:#FFFDF8;--creme:#FBF8F0;--laranja:#E24A15;--verde:#22B35E;--vermelho:#EE3B2E;--noite:#14296F}}
*{{box-sizing:border-box}}
html,body{{margin:0;width:360px;height:640px;overflow:hidden;font-family:'Sora',Arial,sans-serif;-webkit-font-smoothing:antialiased;background:#2547B5}}
#fA{{position:absolute;inset:0;background:radial-gradient(120% 80% at 50% 45%,#2C52C4 0%,#2547B5 55%,#1E3C9E 100%)}}
#fL{{position:absolute;inset:0;background:radial-gradient(120% 80% at 50% 45%,#F0602A 0%,#E24A15 55%,#C93D0E 100%);opacity:0}}
.lgo.mini{{position:absolute;left:50%;top:96px;transform:translateX(-50%);font-size:23px;opacity:1}}
.mini .bal{{border-width:2px}} .mini .bal:after{{border-right-width:2px;border-bottom-width:2px}}
#miniL .b{{color:var(--noite)}}
{tc}
.tc-card{{background:var(--branco);border:3px solid var(--noite);border-radius:24px;box-shadow:7px 8px 0 var(--noite);padding:20px 16px 20px;color:var(--azul)}}
.tc-card{{width:330px;height:300px;display:flex;flex-direction:column;justify-content:center;padding:18px 31px}}
.tc-card h3{{font-size:23px;margin:0 0 14px;text-align:center;letter-spacing:-.04em;font-weight:800}}
.tc-par{{gap:12px}}
.tc-box{{border-color:var(--azul)}}
.tc-marca{{width:36px;height:36px;font-size:19px;top:-13px;right:-11px;transform:scale(0)}}
.tc-lab{{font-size:14.5px;font-weight:500!important;text-align:center;margin-top:10px;line-height:1.25;min-height:2.5em;letter-spacing:-.01em}}
.tc-box{{aspect-ratio:1;display:flex;align-items:flex-end;justify-content:center;padding:8px 6px 4px!important}}
.tc-box svg{{width:auto!important;height:100%!important}}
.tc-frase{{display:none;font-size:15.5px;text-align:center;margin:16px 4px 0;min-height:2.7em;line-height:1.35}}
.tc-fig{{transition:none;transform-origin:50% 60%}}
.item{{position:absolute;top:0;left:0;width:300px}}
.item.tc-card{{width:330px}}
#trilho{{position:absolute;left:0;top:0;width:360px;height:640px}}
#intro{{position:absolute;width:300px;height:300px}}
#intro .q{{position:absolute;left:0;top:0;width:300px;height:300px;border-radius:30px;background:var(--creme);border:3px solid var(--noite);box-shadow:7px 8px 0 var(--noite)}}
#intro svg{{position:absolute;left:45px;top:28px;width:220px;height:242px;overflow:visible}}
#oi{{position:absolute;left:190px;top:26px;background:#FFFDF8;color:var(--azul);font-weight:800;font-size:20px;padding:7px 14px 9px;border:3px solid var(--noite);border-radius:999px;transform:scale(0);transform-origin:10% 100%}}
#oi:after{{content:"";position:absolute;left:14px;bottom:-8px;width:11px;height:11px;background:#FFFDF8;border-right:3px solid var(--noite);border-bottom:3px solid var(--noite);transform:rotate(45deg)}}
#titulo{{position:absolute;left:0;right:0;top:118px;text-align:center;color:var(--creme);font-weight:800;font-size:30px;letter-spacing:-.045em;line-height:1.1}}
#titulo .w{{display:inline-block;opacity:0}} #titulo .k{{color:var(--amarelo-claro)}}
.lgo{{position:absolute;left:50%;top:70px;display:inline-flex;flex-direction:column;align-items:center;font-weight:800;letter-spacing:-.065em;line-height:.84;color:var(--creme);font-size:38px;padding-top:1.02em;transform-origin:50% 0;opacity:0}}
.lgo .a{{font-size:1.527em}} .lgo .b{{color:var(--amarelo-claro)}}
.lgo .bal{{position:absolute;top:0;left:50%;font-size:.34em;width:7.26em;height:2.95em;padding:0 0 .08em;display:flex;align-items:center;justify-content:center;transform:translateX(calc(-50% - .49em)) rotate(-2.5deg);background:#FFFDF8;color:var(--azul);border:3px solid var(--noite);border-radius:999px;letter-spacing:-.03em;line-height:1}}
.lgo .bal:after{{content:"";position:absolute;background:#FFFDF8;left:46%;margin-left:-.34em;bottom:-.5em;width:.7em;height:.7em;border-right:3px solid var(--noite);border-bottom:3px solid var(--noite);transform:rotate(45deg)}}
.lgo .ln{{display:block}}
#cel{{position:absolute;left:50%;top:220px;width:178px;margin-left:-89px;opacity:0}}
#cel img{{width:100%;display:block;filter:drop-shadow(0 18px 26px rgba(8,20,70,.45))}}
#leque{{position:absolute;inset:0;opacity:0}}
#leque .lq{{position:absolute;left:15px;top:250px;transform-origin:50% 50%}}
#leque .tc-marca{{transform:scale(1)}}
#tag{{position:absolute;left:0;right:0;top:302px;text-align:center;color:var(--creme);font-weight:700;font-size:21px;letter-spacing:-.03em;line-height:1.3;opacity:0}}
#tag b{{color:var(--amarelo-claro);font-weight:800}}
#bot{{position:absolute;left:50%;top:392px;transform:translateX(-50%) scale(0);background:var(--laranja);color:#fff;font-weight:800;font-size:20px;letter-spacing:-.02em;padding:14px 30px 16px;border-radius:999px;border:3px solid var(--noite);box-shadow:5px 6px 0 var(--noite);white-space:nowrap}}
#selo{{position:absolute;z-index:10;left:180px;top:318px;transform:translate(-50%,-50%) rotate(-7deg) scale(0);background:var(--amarelo-claro);color:var(--noite);font-weight:800;font-size:29px;letter-spacing:-.03em;padding:8px 22px 10px;border-radius:14px;border:3px solid var(--noite);box-shadow:5px 6px 0 var(--noite)}}
</style></head><body>
<div id="fA"></div><div id="fL"></div>
<div class="lgo mini" id="miniA"><span class="bal">nem doeu!</span><span class="ln a">correr</span><span class="ln b">sem doer</span></div>
<div class="lgo mini" id="miniL"><span class="bal">nem doeu!</span><span class="ln a">correr</span><span class="ln b">sem doer</span></div>
<div id="titulo"><span class="w">Ninguém</span><br><span class="w">te</span> <span class="w">ensinou</span><br><span class="w k">a</span> <span class="w k">correr.</span></div>
<div id="trilho">
 <div class="item" id="intro" data-i="0"><div class="q"></div>{certo}<div id="oi">oi!</div></div>
 {''.join(cards)}
</div>
<div class="lgo" id="logo"><span class="bal">nem doeu!</span><span class="ln a">correr</span><span class="ln b">sem doer</span></div>
<div id="leque">{leque}</div>
<div id="selo">BÔNUS</div>
<div id="tag">Do zero aos 5K,<br><b>sem dor.</b></div>
<div id="bot">Começar hoje →</div>
</body></html>'''
pathlib.Path('p.html').write_text(html)
print('ok')
