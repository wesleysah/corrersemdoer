import re,pathlib,json
from playwright.sync_api import sync_playwright
src=pathlib.Path('/home/claude/corrersemdoer/index.html').read_text(); src=re.sub(r'<link[^>]*fonts.googleapis[^>]*>','',src)
pathlib.Path('/home/claude/corrersemdoer/_lp.html').write_text(src)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':393,'height':700},device_scale_factor=3); pg.goto('file:///home/claude/corrersemdoer/_lp.html'); pg.wait_for_timeout(800)
    r=pg.evaluate("""(()=>{const L=document.querySelector('.hero .lgo'); const fs=parseFloat(getComputedStyle(L).fontSize);
      const g=s=>{const e=L.querySelector(s);const rg=document.createRange();rg.selectNodeContents(e);const r=rg.getBoundingClientRect();return [r.left,r.top,r.width,r.height]};
      return {fs, a:g('.a'), b:g('.b'), bal:(()=>{const r=L.querySelector('.bal').getBoundingClientRect();return [r.left,r.top,r.width,r.height]})()}})()""")
    print(json.dumps(r))
    pg.screenshot(path='/home/claude/trk/lg.png',clip={'x':60,'y':0,'width':273,'height':200})
    b.close()
pathlib.Path('/home/claude/corrersemdoer/_lp.html').unlink()
