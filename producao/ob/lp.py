import re,pathlib
from playwright.sync_api import sync_playwright
src=pathlib.Path('/home/claude/corrersemdoer/index.html').read_text()
src=re.sub(r'<link[^>]*fonts.googleapis[^>]*>','',src)
pathlib.Path('/home/claude/corrersemdoer/_lp.html').write_text(src)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); c=b.new_context(viewport={'width':393,'height':852},device_scale_factor=2,is_mobile=True)
    pg=c.new_page(); pg.goto('file:///home/claude/corrersemdoer/_lp.html'); pg.wait_for_timeout(1500)
    h=pg.evaluate('document.documentElement.scrollHeight'); print('altura',h)
    for y in range(0,h,600): pg.evaluate(f'scrollTo(0,{y})'); pg.wait_for_timeout(120)
    pg.evaluate('scrollTo(0,0)'); pg.wait_for_timeout(300)
    pg.screenshot(path='/home/claude/ob/lp_full.png',full_page=True); b.close()
