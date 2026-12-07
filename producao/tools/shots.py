import sys, json, re, pathlib
from playwright.sync_api import sync_playwright
src = pathlib.Path(sys.argv[1]).read_text()
out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
w = int(sys.argv[3]) if len(sys.argv)>3 else 393
h = int(sys.argv[4]) if len(sys.argv)>4 else 852
src = re.sub(r'<link href="https://fonts.googleapis.com[^>]*>', '', src)
src = src.replace('</style>', ":root{--st:59px!important;--sb:34px!important}body,button,input{font-family:'Poppins',Arial,sans-serif!important}</style>", 1)
tmp = pathlib.Path('/tmp/csd_render.html'); tmp.write_text(src)
state = {"v":1,"ok":True,"nome":"Wes","perfil":"x","nivel":0,"dias":[1,3,5],"week":0,"sess":1,"leve":True,"pausa":None,"hist":[{"ts":1764950000000,"tipo":"corrida","titulo":"Treino 1","dur":300,"cor":"vermelho"}],"forcaN":0,"conq":["primeiro","ouviu"],"aviso":"Pé no freio. O próximo treino tá mais leve, de propósito."}
cenas = [
 ("01_hoje","go('hoje')"),
 ("02_plano","go('plano')"),
 ("03_tecnica","go('tecnica')"),
 ("04_evolucao","go('evolucao')"),
 ("05_extras","go('extras')"),
 ("06_forcalista","go('forcaLista')"),
 ("07_corre","iniciaPlayer(treino(0,0,false),'corrida'); PL.i=PL.segs.findIndex(s=>s.t==='corre'); render()"),
 ("08_caminha","PL.i=PL.segs.findIndex(s=>s.t==='caminha'); render()"),
 ("09_encerrar","A.sair()"),
 ("10_prep","fecha(); clearInterval(tick); PL=null; iniciaPlayer(treinoForca('A'),'forca'); render()"),
 ("11_ex_agach","PL.i=1; render()"),
 ("12_pausa","PL.i=2; render()"),
 ("13_ex_ponte","PL.i=3; render()"),
 ("14_check1","clearInterval(tick); PL=null; go('checkin',{r:{completo:true,tipo:'corrida',dur:300,runSec:180},passo:1})"),
 ("15_check2","go('checkin',{r:{completo:true,tipo:'corrida',dur:300,runSec:180},passo:2})"),
]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    ctx = b.new_context(viewport={'width':w,'height':h}, device_scale_factor=2, is_mobile=True, has_touch=True)
    ctx.add_init_script("localStorage.setItem('csd_app_v1', %s); window.speechSynthesis && (speechSynthesis.speak=()=>{});" % json.dumps(json.dumps(state)))
    pg = ctx.new_page()
    errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file:///tmp/csd_render.html'); pg.wait_for_timeout(400)
    for nome, js in cenas:
        try:
            pg.evaluate("()=>{"+js+"}"); pg.wait_for_timeout(350)
            pg.evaluate("()=>{document.querySelectorAll('*').forEach(e=>{e.style.animationPlayState='paused'})}")
            # report horizontal overflow and elements outside viewport
            info = pg.evaluate("""()=>{const W=innerWidth,H=innerHeight;let o=[];document.querySelectorAll('#app *, #modal *').forEach(e=>{const r=e.getBoundingClientRect(); if(r.width&&(r.right>W+1||r.left<-1)) o.push(e.tagName+'.'+e.className+' '+Math.round(r.left)+'-'+Math.round(r.right));}); return {sw:document.documentElement.scrollWidth, sh:document.documentElement.scrollHeight, over:o.slice(0,5)} }""")
            pg.screenshot(path=str(out/f'{nome}.png'))
            print(nome, info)
        except Exception as e:
            print(nome, 'ERRO', e)
    print('pageerrors', errs[:3])
    b.close()
