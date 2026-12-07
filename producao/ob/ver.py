import re,json,pathlib
from playwright.sync_api import sync_playwright
src=pathlib.Path('/home/claude/corrersemdoer/app/index.html').read_text()
src=re.sub(r'<link href="https://fonts.googleapis.com[^>]*>','',src).replace('</style>',":root{--st:59px!important;--sb:34px!important}</style>",1)
pathlib.Path('/tmp/v.html').write_text(src)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); c=b.new_context(viewport={'width':393,'height':852},device_scale_factor=3,is_mobile=True)
    pg=c.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(e.message)); pg.goto('file:///tmp/v.html'); pg.wait_for_timeout(600)
    pg.evaluate("()=>{OB.passo=0; go('ob'); document.getAnimations().forEach(a=>{a.pause();a.currentTime=(a.animationName==='entra')?9999:800})}"); pg.wait_for_timeout(300)
    pg.screenshot(path='ob_final.png')
    pg.evaluate("()=>{OB.passo=6; go('ob')}"); pg.wait_for_timeout(400); pg.evaluate("window.scrollTo(0,9999)"); pg.wait_for_timeout(200)
    pg.screenshot(path='parq_fim.png'); print(errs)
