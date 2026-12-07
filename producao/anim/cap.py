import re,json,pathlib,time,sys
sys.path.insert(0,'/home/claude/sb')
from playwright.sync_api import sync_playwright
exec(open('/home/claude/sb/telas.py').read().split('cenas=[')[0])  # reaproveita estado demo
O='/home/claude/anim/tel/'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); c=b.new_context(viewport={'width':393,'height':852},device_scale_factor=3,is_mobile=True)
    c.add_init_script("localStorage.setItem('csd_app_v1',%s)"%json.dumps(json.dumps(st)))
    pg=c.new_page(); pg.goto('file:///tmp/sb.html'); pg.wait_for_timeout(400)
    pg.evaluate("()=>{iniciaPlayer(treino(3,1,false),'corrida'); PL.i=PL.segs.findIndex(s=>s.t==='corre'); render(); clearInterval(tick)}"); pg.wait_for_timeout(700)
    for k in range(10):
        pg.evaluate("k=>{document.getElementById('clk').textContent='1:'+String(59-k).padStart(2,'0'); document.getElementById('tot').textContent='Tempo total 0:'+String(1+k).padStart(2,'0')}",k)
        pg.screenshot(path=O+f'corre_{k}.png')
    pg.evaluate("()=>{PL.i=PL.segs.findIndex(s=>s.t==='caminha'); render(); clearInterval(tick)}"); pg.wait_for_timeout(700)
    for k in range(6):
        pg.evaluate("k=>{document.getElementById('clk').textContent='1:'+String(58-k).padStart(2,'0'); document.getElementById('tot').textContent='Tempo total 2:'+String(2+k).padStart(2,'0')}",k)
        pg.screenshot(path=O+f'caminha_{k}.png')
    pg.evaluate("()=>{PL=null; go('plano')}"); pg.wait_for_timeout(900)
    pg.screenshot(path=O+'jornada_full.png',full_page=True)
    y=pg.evaluate("()=>{const m=document.querySelector('.jmarco.on');const r=m.getBoundingClientRect();return r.top+scrollY}"); print('marco',y)
    pg.evaluate("()=>go('forcaLista')"); pg.wait_for_timeout(900); pg.evaluate("scrollTo(0,0)")
    pg.screenshot(path=O+'forca_full.png',full_page=True)
    print(pg.evaluate("()=>[innerHeight,document.documentElement.scrollHeight]"))
    b.close()
