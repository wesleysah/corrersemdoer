import sys, json, re, pathlib
from playwright.sync_api import sync_playwright
src = pathlib.Path(sys.argv[1]).read_text(); out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
src = re.sub(r'<link href="https://fonts.googleapis.com[^>]*>', '', src)
src = src.replace('</style>', ":root{--st:59px!important;--sb:34px!important}body,button,input{font-family:'Poppins',Arial,sans-serif!important}</style>", 1)
pathlib.Path('/tmp/csd_all.html').write_text(src)
state = {"v":1,"ok":True,"nome":"Wes","perfil":"x","nivel":0,"dias":[1,3,5],"week":0,"sess":1,"leve":True,"pausa":None,"hist":[{"ts":1764950000000,"tipo":"corrida","titulo":"Treino 1","dur":300,"cor":"vermelho"}],"forcaN":0,"conq":["primeiro","ouviu"],"aviso":"Pé no freio. O próximo treino tá mais leve, de propósito."}
R="{r:{completo:true,tipo:'corrida',dur:1500,runSec:480,week:0,sess:0,leve:false,titulo:'Treino 1'},out:{cor:'%s'},dor:false,esf:''}"
cenas=[(f"ob{p}", f"tela='ob'; OB.passo={p}; OB.nome='Wes'; render()") for p in [0,1,2,3,4,41,5,6,7,71,8]]
cenas+=[("hoje","go('hoje')"),("plano","go('plano')"),("tecnica","go('tecnica')"),("tecitem","go('tecItem',{id:TEC[0].id})"),("tecitem2","go('tecItem',{id:TEC[TEC.length-1].id})"),
("prova","go('prova')"),("instalar","go('instalar',{so:'ios'})"),("evolucao","go('evolucao')"),("extras","go('extras')"),("dias","go('dias',{d:[1,3,5]})"),("forcalista","go('forcaLista')"),
("res_verde","go('resultado',"+R%'verde'+")"),("res_amarelo","go('resultado',"+R%'amarelo'+")"),("res_vermelho","go('resultado',"+R%'vermelho'+")"),
("forcafim","go('forcaFim',{r:{completo:true}})"),("check1","go('checkin',{r:{completo:true},passo:1})"),("check2","go('checkin',{r:{completo:true},passo:2,onde:'Joelho'})"),
("modal_recomecar","go('evolucao'); A.recomecar()"),("modal_conq","fecha(); joelhoDiz(CONQ[0].msg,'Conquista: '+CONQ[0].n)"),
("p_aquece","fecha(); iniciaPlayer(treino(0,0,false),'corrida'); render()"),("p_corre","PL.i=PL.segs.findIndex(s=>s.t==='corre'); render()"),("p_caminha","PL.i=PL.segs.findIndex(s=>s.t==='caminha'); render()"),("p_encerrar","A.sair()"),
("f_prep","fecha(); clearInterval(tick); PL=null; iniciaPlayer(treinoForca('A'),'forca'); render()")]
cenas+=[(f"f_{i:02d}", f"PL.i={i}; render()") for i in range(1,11)]
cenas+=[("fb_ex","clearInterval(tick); PL=null; iniciaPlayer(treinoForca('B'),'forca'); PL.i=1; render()")]+[(f"fb_{i:02d}", f"PL.i={i}; render()") for i in (3,5,7,9)]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    ctx=b.new_context(viewport={'width':393,'height':852}, device_scale_factor=2, is_mobile=True, has_touch=True)
    ctx.add_init_script("localStorage.setItem('csd_app_v1', %s);" % json.dumps(json.dumps(state)))
    pg=ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file:///tmp/csd_all.html'); pg.wait_for_timeout(400)
    for n,js in cenas:
        try:
            pg.evaluate("()=>{"+js+"}"); pg.wait_for_timeout(250)
            pg.evaluate("()=>{document.querySelectorAll('*').forEach(e=>e.style.animationPlayState='paused')}")
            pg.screenshot(path=str(out/f'{n}.png'), full_page=True)
        except Exception as e: print(n,'ERRO',str(e)[:150])
    print('erros',errs[:3]); b.close()
