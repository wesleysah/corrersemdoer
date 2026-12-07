import re,pathlib
from playwright.sync_api import sync_playwright
src=pathlib.Path('/home/claude/corrersemdoer/index.html').read_text(); src=re.sub(r'<link[^>]*fonts.googleapis[^>]*>','',src)
pathlib.Path('/home/claude/corrersemdoer/_lp.html').write_text(src)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':393,'height':852},device_scale_factor=2,is_mobile=True); pg.goto('file:///home/claude/corrersemdoer/_lp.html'); pg.wait_for_timeout(800)
    r=pg.evaluate("(()=>{const e=document.querySelector('.bonus-grid');const r=e.getBoundingClientRect();return [r.top+scrollY,r.height,getComputedStyle(e).display]})()"); print(r)
    pg.screenshot(path='/home/claude/trk/oferta.png',full_page=True,clip={'x':0,'y':r[0]-500,'width':393,'height':900}); b.close()
pathlib.Path('/home/claude/corrersemdoer/_lp.html').unlink()
