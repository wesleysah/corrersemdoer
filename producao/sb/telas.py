import re,json,pathlib,time
from playwright.sync_api import sync_playwright
src=pathlib.Path('/home/claude/corrersemdoer/app/index.html').read_text()
src=re.sub(r'<link href="https://fonts.googleapis.com[^>]*>','',src).replace('</style>',":root{--st:59px!important;--sb:34px!important}body,button,input{font-family:'Poppins',Arial,sans-serif!important}</style>",1)
pathlib.Path('/tmp/sb.html').write_text(src)
now=int(time.time()*1000); D=86400000
hist=[{"ts":now-d*D,"tipo":"corrida","titulo":"Treino","dur":1500,"runSec":r,"cor":"verde","completo":True} for d,r in [(25,360),(23,360),(21,360),(18,480),(16,480),(14,540),(11,540),(9,720),(7,720),(4,720),(2,720)]]
hist+=[{"ts":now-3*D,"tipo":"forca","titulo":"Fortalecimento A","dur":600,"cor":"forca"},{"ts":now-10*D,"tipo":"forca","titulo":"Fortalecimento B","dur":600,"cor":"forca"}]
hist.sort(key=lambda x:x['ts'])
st={"v":1,"ok":True,"nome":"Ana","dias":[1,3,5],"week":3,"sess":1,"hist":hist,"forcaN":2,"conq":["primeiro","semana1","ouviu","forca1"],"aviso":"Treino feito hoje. Agora é descansar e beber água.","semAvisoSom":True}
R="{r:{completo:true,tipo:'corrida',dur:1500,runSec:720,week:3,sess:1,leve:false},out:{cor:'verde'},dor:false,esf:''}"
cenas=[("joelho_ob","OB.passo=0; go('ob')",[".art",".h1"]),
 ("home","go('hoje')",[".card.next",".card:not(.next)"]),
 ("home2","go('hoje'); window.scrollTo(0,520)",[".card:not(.next)"]),
 ("corre","iniciaPlayer(treino(3,1,false),'corrida'); PL.i=PL.segs.findIndex(s=>s.t==='corre'); render()",[".fase",".clock",".pfig",".metro"]),
 ("caminha","PL.i=PL.segs.findIndex(s=>s.t==='caminha'); render()",[".pfig",".fase"]),
 ("check","clearInterval(tick); PL=null; go('checkin',{r:{completo:true},passo:1})",[".opt"]),
 ("pefreio","go('resultado',{r:{completo:true,tipo:'corrida',dur:1500,runSec:720,week:3,sess:1},out:{cor:'amarelo'},dor:true,esf:''})",[".light","h1"]),
 ("jornada","go('plano'); setTimeout(()=>{const m=document.querySelector('.jmarco.on'); m&&m.scrollIntoView({block:'center'});},150)",[".jmarco.on",".jcorre","#jAtual"]),
 ("forca","go('forcaLista')",[".card.ex"]),
 ("exerc","iniciaPlayer0(treinoForca('A'),'forca'); PL.i=1; render()",[".exfig"]),
 ("evo","clearInterval(tick); PL=null; go('evolucao')",[".anel",".trio",".card"]),
 ("res","go('resultado',"+R+"); setTimeout(()=>window.scrollTo(0,9999),300)",[".leque"]),
]
out={}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); c=b.new_context(viewport={'width':393,'height':852},device_scale_factor=3,is_mobile=True)
    c.add_init_script("localStorage.setItem('csd_app_v1',%s)"%json.dumps(json.dumps(st)))
    pg=c.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(e.message))
    pg.goto('file:///tmp/sb.html'); pg.wait_for_timeout(400)
    for n,js,sels in cenas:
        pg.evaluate("()=>{"+js+"}"); pg.wait_for_timeout(900)
        if n=='res': pg.wait_for_function("()=>document.getElementById('lq2')&&document.getElementById('lq2').naturalWidth>0",timeout=20000); pg.evaluate("window.scrollTo(0,9999)"); pg.wait_for_timeout(300)
        pg.screenshot(path=f'/home/claude/sb/{n}.png')
        bx={}
        for s in sels:
            bx[s]=pg.evaluate("s=>[...document.querySelectorAll(s)].map(e=>{const r=e.getBoundingClientRect();return [r.left,r.top,r.width,r.height]})",s)
        out[n]=bx
    print(errs)
    b.close()
json.dump(out,open('/home/claude/sb/boxes.json','w'))
