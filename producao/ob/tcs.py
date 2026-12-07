import re,pathlib
from playwright.sync_api import sync_playwright
src=pathlib.Path('/home/claude/corrersemdoer/index.html').read_text(); src=re.sub(r'<link[^>]*fonts.googleapis[^>]*>','',src)
pathlib.Path('/home/claude/corrersemdoer/_lp.html').write_text(src)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':393,'height':852},device_scale_factor=2,is_mobile=True); pg.goto('file:///home/claude/corrersemdoer/_lp.html'); pg.wait_for_timeout(800)
    pg.evaluate("document.querySelector('.tc-trilho').scrollIntoView({block:'center'})"); pg.wait_for_timeout(400)
    for i in range(6):
        pg.evaluate(f"(()=>{{const t=document.querySelector('.tc-trilho');const c=t.children[{i}];t.scrollLeft=c.offsetLeft-(t.clientWidth-c.clientWidth)/2}})()"); pg.wait_for_timeout(350)
        r=pg.evaluate("(()=>{const r=document.querySelector('.tc-trilho').getBoundingClientRect();return [r.top,r.height]})()")
        pg.screenshot(path=f'/home/claude/trk/tc{i}.png',clip={'x':0,'y':r[0],'width':393,'height':r[1]})
    b.close()
pathlib.Path('/home/claude/corrersemdoer/_lp.html').unlink()
