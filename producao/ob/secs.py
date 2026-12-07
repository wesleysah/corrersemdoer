import re,pathlib
from playwright.sync_api import sync_playwright
src=pathlib.Path('/home/claude/corrersemdoer/index.html').read_text(); src=re.sub(r'<link[^>]*fonts.googleapis[^>]*>','',src)
pathlib.Path('/home/claude/corrersemdoer/_lp.html').write_text(src)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':393,'height':852},device_scale_factor=2,is_mobile=True); e=[]; pg.on('pageerror',lambda x:e.append(x.message))
    pg.goto('file:///home/claude/corrersemdoer/_lp.html'); pg.wait_for_timeout(800)
    for i,sel in enumerate(['.sec-tecnica','.bonus-grid','.oferta-bonus']):
        y=pg.evaluate(f"document.querySelector('{sel}').getBoundingClientRect().top+scrollY")
        pg.screenshot(path=f'/home/claude/trk/sec{i}.png',full_page=True,clip={'x':0,'y':max(0,y-(80 if i==0 else 380)),'width':393,'height':800})
    print(e, pg.evaluate('document.documentElement.scrollWidth')); b.close()
pathlib.Path('/home/claude/corrersemdoer/_lp.html').unlink()
