"""Grava as telas do app em movimento, quadro a quadro (30 fps), com o tempo das animações controlado."""
import re, json, pathlib, time, sys, base64, os
from playwright.sync_api import sync_playwright
exec(open('/home/claude/sb/telas.py').read().split('cenas=[')[0])   # src (com Poppins) e estado demo st, R
src = src.replace("font-family:'Poppins',Arial,sans-serif!important", "font-family:'Sora',Arial,sans-serif!important")
NOVO = json.load(open('/home/claude/anim/ART_novo.json'))
FPS = 30
OUT = '/home/claude/anim/mov/'; os.makedirs(OUT, exist_ok=True)

# 1) bonecos correndo/caminhando animados
m = re.search(r'const\s+ART\s*=\s*', src); ART, end = json.JSONDecoder().raw_decode(src[m.end():])
ART['corre'] = NOVO['corre']; ART['anda'] = NOVO['anda']
src = src[:m.end()] + json.dumps(ART, ensure_ascii=False) + src[m.end() + end:]
# 2) nova tela de boas-vindas (palco laranja chapado, só "Bora começar")
CSS = '''
.lgo{display:inline-flex;flex-direction:column;align-items:center;font-weight:800;letter-spacing:-.05em;line-height:.84;font-size:22px;position:relative}
.lgo .a{font-size:1.527em}.lgo .bal{position:relative;align-self:center;margin:0 0 7px 22px;background:#FFFDF8;color:var(--azul);border:2.5px solid var(--azul);border-radius:999px;font-size:11px;letter-spacing:-.02em;padding:4px 10px 5px;transform:rotate(-5deg)}
.lgo .bal:after{content:'';position:absolute;left:44%;bottom:-7px;width:10px;height:10px;background:#FFFDF8;border-right:2.5px solid var(--azul);border-bottom:2.5px solid var(--azul);transform:rotate(45deg)}
.fala{position:relative;display:inline-block;background:#FFFDF8;color:var(--azul);border:3px solid var(--azul);border-radius:22px;padding:10px 18px;font-weight:800;font-size:19px;letter-spacing:-.02em;box-shadow:4px 4px 0 var(--azul)}
.fala:after{content:'';position:absolute;left:50%;bottom:-10px;width:16px;height:16px;margin-left:-8px;background:#FFFDF8;border-right:3px solid var(--azul);border-bottom:3px solid var(--azul);transform:rotate(45deg)}
.obA{min-height:100vh;display:flex;flex-direction:column;background:var(--creme)}
.obA .palco{position:relative;flex:1;background:var(--laranja);overflow:hidden;display:flex;flex-direction:column;align-items:center;padding:calc(18px + var(--st)) 24px 54px}
.obA .lgo{color:var(--creme)}.obA .lgo .b{color:#FFE14A}
.obA .fala{margin-top:30px;z-index:1}
.obA .art{width:200px;margin-top:22px;z-index:1;transform-origin:50% 90%;animation:balanca 1.6s ease-in-out infinite alternate}
.obA .folha{background:var(--creme);border-radius:30px 30px 0 0;margin-top:-30px;position:relative;padding:30px 36px calc(30px + var(--sb));text-align:center}
.obA h1{font-size:25px;line-height:1.12;color:var(--azul);letter-spacing:-.03em;max-width:260px;margin:0 auto}
.obA .sub{margin:10px auto 0;font-size:14.5px;max-width:250px}
.obA .btn{margin-top:24px}
'''
LOGO = '<div class="lgo"><span class="bal">nem doeu!</span><span class="a">correr</span><span class="b">sem doer</span></div>'
HA = ("'<div class=\"obA\"><div class=\"palco\">" + LOGO + "<div class=\"fala\">Oi! Eu sou o Joelho.</div>'+art('joelho')+'</div>"
      "<div class=\"folha\"><h1>Vou te levar até os 5K sem dor.</h1><p class=\"sub\">Antes, 2 minutinhos pra te conhecer.</p>"
      "<button class=\"btn\" data-act=\"obNext\">Bora começar</button></div></div>'")
old = re.search(r"  if\(p===0\) return '.*?';\n", src).group(0)
src = src.replace(old, "  if(p===0) return " + HA + ";\n").replace('</style>', CSS + '</style>', 1)
pathlib.Path('/tmp/mov.html').write_text(src)

CTRL = r'''()=>{
window.__T = t => {
  document.getAnimations().forEach(a => { try{ a.pause(); const n = a.animationName || ''; a.currentTime = (n==='entra') ? 99999 : t*1000; }catch(e){} });
  document.querySelectorAll('svg').forEach(s => { try{ if(s.ownerSVGElement) return; s.pauseAnimations(); s.setCurrentTime(t); }catch(e){} });
};
window.__box = sel => { const e = typeof sel==='string' ? document.querySelector(sel) : sel; if(!e) return null; const r = e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; };
window.__evoIni = () => {
  const c = document.querySelectorAll('.anel svg circle')[1]; const da = c.getAttribute('stroke-dasharray').split(' ').map(Number);
  const nums = [...document.querySelectorAll('.anel-tx b, .trio b')].map(b => ({el:b, v:parseInt(b.textContent), suf:b.textContent.replace(/[0-9]/g,'')}));
  const bars = [...document.querySelectorAll('.barras .bc')].map(bc => ({i:bc.querySelector('i'), h:parseFloat(bc.querySelector('i').style.height), s:bc.querySelector('span'), tx:bc.querySelector('span').textContent}));
  window.__evo = {c, L:da[0], C:da[1], nums, bars};
};
window.__evoSet = t => {
  const E = window.__evo, ease = x => 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3);
  const p = ease((t - 0.35) / 1.3);
  E.c.setAttribute('stroke-dasharray', (E.L * p).toFixed(1) + ' ' + E.C);
  E.nums.forEach(n => n.el.textContent = Math.round(n.v * p) + n.suf);
  E.bars.forEach((b, k) => { const q = ease((t - 0.5 - k * 0.09) / 0.6); b.i.style.height = Math.max(0.0, b.h * q) + '%'; b.s.style.opacity = q > 0.9 ? 1 : 0; });
};
}'''
BAND = "<style id='band'>body:before{content:'';position:fixed;left:0;right:0;top:0;height:50px;background:var(--creme);z-index:99}</style>"

def run(cenas):
    taps = {}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
        c = b.new_context(viewport={'width': 393, 'height': 852}, device_scale_factor=3, is_mobile=True)
        c.add_init_script("localStorage.setItem('csd_app_v1',%s)" % json.dumps(json.dumps(st)))
        pg = c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(e.message))
        pg.goto('file:///tmp/mov.html'); pg.wait_for_timeout(500); pg.evaluate(CTRL)
        def shot(nome, k): pg.screenshot(path=f'{OUT}{nome}_{k:04d}.jpg', type='jpeg', quality=92)
        for nome, dur, setup, porquadro in cenas:
            pg.evaluate('()=>{try{clearInterval(tick)}catch(e){}; window.scrollTo(0,0); const b=document.getElementById("band"); b&&b.remove()}')
            pg.evaluate('()=>{' + setup + '}'); pg.wait_for_timeout(700)
            n = round(dur * FPS); estado = {}
            for k in range(n):
                t = k / FPS
                if porquadro: porquadro(pg, t, estado, taps, nome)
                pg.evaluate('t=>window.__T(t)', t)
                shot(nome, k)
            print(nome, n, errs[-3:], flush=True)
        b.close()
    json.dump(taps, open(OUT + 'taps_' + '_'.join(x[0] for x in cenas) + '.json', 'w'))

# ---------- comportamento de cada cena ----------
def relogio(pg, t, base_seg, tot0, prefixo):
    s = base_seg - int(t); tt = tot0 + int(t)
    pg.evaluate("([a,b])=>{const c=document.getElementById('clk'); if(c) c.textContent=a; const d=document.getElementById('tot'); if(d) d.textContent=b}",
                [f'{s // 60}:{s % 60:02d}', f'Tempo total {tt // 60}:{tt % 60:02d}'])

def corre1(pg, t, e, taps, n): relogio(pg, t, 119, 1, '')
def corre3(pg, t, e, taps, n):
    troca = 12.85 - 9.7
    if t < troca: relogio(pg, t + 7, 119, 1, '')
    else:
        if not e.get('cam'):
            pg.evaluate("()=>{PL.i=PL.segs.findIndex(s=>s.t==='caminha'); render(); clearInterval(tick)}"); e['cam'] = 1
        relogio(pg, t - troca, 120, 128, '')
def rola(px_ini, px_fim, t0, t1):
    def f(pg, t, e, taps, n):
        if not e.get('ini'):
            pg.evaluate("()=>document.head.insertAdjacentHTML('beforeend', `" + BAND + "`)"); e['ini'] = 1
        q = min(1, max(0, (t - t0) / (t1 - t0))); q = q * q * (3 - 2 * q)
        pg.evaluate('y=>window.scrollTo(0,y)', px_ini + (px_fim - px_ini) * q)
    return f
def jornada(pg, t, e, taps, n):
    if not e.get('ini'):
        pg.evaluate("()=>document.head.insertAdjacentHTML('beforeend', `" + BAND + "`)"); e['ini'] = 1
        e['H'] = pg.evaluate('()=>document.documentElement.scrollHeight-innerHeight')
    q = min(1, max(0, (t - 0.5) / 6.3)); q = q * q * (3 - 2 * q)
    pg.evaluate('y=>window.scrollTo(0,y)', e['H'] * (1 - q))
def forca(pg, t, e, taps, n):
    if not e.get('ini'):
        pg.evaluate("()=>document.head.insertAdjacentHTML('beforeend', `" + BAND + "`)"); e['ini'] = 1
        e['H'] = pg.evaluate('()=>document.documentElement.scrollHeight-innerHeight')
    q = min(1, max(0, (t - 0.8) / 3.7)); q = q * q * (3 - 2 * q)
    pg.evaluate('y=>window.scrollTo(0,y)', e['H'] * q)
def check(pg, t, e, taps, n):
    passos = [(1.8, "()=>window.__box(document.querySelectorAll('.opt')[1])", "()=>A.ckDoeu()"),
              (2.65, "()=>window.__box([...document.querySelectorAll('.dia')].find(b=>b.textContent==='Joelho'))", "()=>{P.onde='Joelho'; render()}"),
              (3.15, "()=>window.__box(document.querySelectorAll('.opt')[1])", "()=>{P.nivel='media'; render()}"),
              (3.7, None, "()=>go('resultado',{r:{completo:true,tipo:'corrida',dur:1500,runSec:720,week:3,sess:1},out:{cor:'amarelo',motivo:'media'},dor:{onde:'Joelho',nivel:'media'},esf:''})")]
    for i, (tt, box, act) in enumerate(passos):
        if t >= tt and not e.get(i):
            if box: taps.setdefault(n, []).append([tt, pg.evaluate(box)])
            pg.evaluate(act); e[i] = 1
def evo(pg, t, e, taps, n):
    if not e.get('ini'): pg.evaluate('()=>window.__evoIni()'); e['ini'] = 1
    pg.evaluate('t=>window.__evoSet(t)', t)
def res(pg, t, e, taps, n):
    if not e.get('ini'):
        pg.wait_for_function("()=>document.getElementById('lq2')&&document.getElementById('lq2').naturalWidth>0", timeout=20000)
        pg.evaluate("window.scrollTo(0,9999)"); e['ini'] = 1
        for i in range(3):
            d = pg.evaluate("i=>{const im=document.getElementById('lq'+i); const c=document.createElement('canvas'); c.width=im.naturalWidth; c.height=im.naturalHeight; c.getContext('2d').drawImage(im,0,0); return c.toDataURL('image/png')}", i)
            open(OUT + f'story_{i}.png', 'wb').write(base64.b64decode(d.split(',')[1]))

R2 = "{r:{completo:true,tipo:'corrida',dur:1500,runSec:720,week:3,sess:1,leve:false},out:{cor:'verde'},dor:false,esf:''}"
CENAS = {
 'c1': (6.8, "iniciaPlayer(treino(3,1,false),'corrida'); PL.i=PL.segs.findIndex(s=>s.t==='corre'); render(); clearInterval(tick)", corre1),
 'c2': (2.9, "PL=null; OB.passo=0; go('ob')", None),
 'c3': (3.8, "iniciaPlayer(treino(3,1,false),'corrida'); PL.i=PL.segs.findIndex(s=>s.t==='corre'); render(); clearInterval(tick)", corre3),
 'c4': (2.6, "PL=null; go('hoje')", rola(0, 520, 0.3, 2.3)),
 'c5': (7.5, "go('plano')", jornada),
 'c6': (4.8, "go('checkin',{r:{completo:true},passo:1})", check),
 'c7': (5.1, "go('forcaLista')", forca),
 'c8': (3.2, "go('evolucao')", evo),
 'c9': (4.1, "go('resultado'," + R2 + ")", res),
 'c10': (8.2, "go('hoje')", None),
 'cam4': (4.0, "iniciaPlayer(treino(3,1,false),'corrida'); PL.i=PL.segs.findIndex(s=>s.t==='caminha'); render(); clearInterval(tick)", lambda pg,t,e,taps,n: relogio(pg, t, 120, 128, '')),
}
if __name__ == '__main__':
    nomes = sys.argv[1:] or list(CENAS)
    run([(n,) + CENAS[n] for n in nomes])
