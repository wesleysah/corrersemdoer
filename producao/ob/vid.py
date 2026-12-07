import re,pathlib
from playwright.sync_api import sync_playwright
src=pathlib.Path('/home/claude/corrersemdoer/index.html').read_text(); src=re.sub(r'<link[^>]*fonts.googleapis[^>]*>','',src)
pathlib.Path('/home/claude/corrersemdoer/_lp.html').write_text(src)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); c=b.new_context(viewport={'width':393,'height':852},device_scale_factor=2,is_mobile=True)
    pg=c.new_page(); e=[]; pg.on('pageerror',lambda x:e.append(x.message)); pg.goto('file:///home/claude/corrersemdoer/_lp.html'); pg.wait_for_timeout(800)
    pg.evaluate("document.querySelector('.tel-video').scrollIntoView({block:'center'})"); pg.wait_for_timeout(2500)
    print(pg.evaluate("(()=>{const v=document.getElementById('vj');return [v.paused,v.muted,v.controls,document.getElementById('somJoelho').textContent]})()"))
    pg.click('#somJoelho'); pg.wait_for_timeout(300)
    print(pg.evaluate("(()=>{const v=document.getElementById('vj');return [v.muted,document.getElementById('somJoelho').textContent]})()"))
    pg.screenshot(path='/home/claude/trk/vid.png'); print(e); b.close()
pathlib.Path('/home/claude/corrersemdoer/_lp.html').unlink()
