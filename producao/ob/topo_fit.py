import re,pathlib
from playwright.sync_api import sync_playwright
src=pathlib.Path('/home/claude/corrersemdoer/index.html').read_text(); src=re.sub(r'<link[^>]*fonts.googleapis[^>]*>','',src)
pathlib.Path('/home/claude/corrersemdoer/_lp.html').write_text(src)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for i,(w,h) in enumerate([(393,660),(375,560),(430,740)]):
        c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=2,is_mobile=True); pg=c.new_page(); pg.goto('file:///home/claude/corrersemdoer/_lp.html'); pg.wait_for_timeout(800)
        pg.evaluate("document.getAnimations().forEach(a=>{a.pause();a.currentTime=0})")
        bt=pg.evaluate("(()=>{const r=document.querySelector('.hero .btn').getBoundingClientRect();return r.bottom})()")
        print(w,h,'botão termina em',round(bt)); pg.screenshot(path=f'/home/claude/trk/fit{i}.png'); c.close()
    b.close()
pathlib.Path('/home/claude/corrersemdoer/_lp.html').unlink()
