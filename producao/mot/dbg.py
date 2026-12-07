from playwright.sync_api import sync_playwright
import re
src=open('grava.py').read()
SETUP=re.search(r"SETUP = r'''(.*?)'''",src,re.S).group(1)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':360,'height':640})
    pg.goto('file:///home/claude/mot/p.html'); pg.wait_for_timeout(500); pg.evaluate(SETUP)
    print(pg.evaluate('''()=>{const o=[];for(const t of [0,0.1,0.2]){const k=__perna.pesado; k.svg.setCurrentTime(t);
      const pts=[...k.svg.querySelectorAll('path')].filter(p=>p.getAttribute('stroke')=='#F2BE96').map(p=>p.getAttribute('d').slice(0,40));
      const q=k.p.getPointAtLength(k.L); const tl=k.p.getTotalLength(); o.push([t,k.L,tl,q.x,q.y,pts.length]);}
      return JSON.stringify(o)+' '+[...__perna.pesado.svg.querySelectorAll('path')].filter(p=>p.getAttribute('stroke')=='#F2BE96').map(p=>p.getAttribute('d').slice(0,30)).join(' | ')}'''))
    b.close()
