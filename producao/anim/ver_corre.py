import json
from playwright.sync_api import sync_playwright
N=json.load(open('ART_novo.json'))
html='<html><body style="margin:0;background:#E24A15">'+''.join(f'<div style="display:inline-block;width:150px;background:#fff8;margin:2px">{N[k]}</div>' for k in ['corre']*8)+'<br>'+''.join(f'<div style="display:inline-block;width:150px;background:#fff8;margin:2px">{N[k]}</div>' for k in ['anda']*8)+'</body></html>'
open('/tmp/vc.html','w').write(html)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':1250,'height':360})
    pg.goto('file:///tmp/vc.html'); pg.wait_for_timeout(300)
    pg.evaluate("()=>{const s=[...document.querySelectorAll('svg')]; s.forEach((v,i)=>{v.pauseAnimations(); v.setCurrentTime(i<8? i*0.56/8 : (i-8)*1.0/8)})}")
    pg.wait_for_timeout(100); pg.screenshot(path='/home/claude/trk/corre_ciclo.png'); b.close()
