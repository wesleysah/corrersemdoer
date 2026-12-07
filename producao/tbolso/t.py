from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':390,'height':844},device_scale_factor=2)
    errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
    pg.goto('file:///home/claude/corrersemdoer/app/index.html'); pg.wait_for_timeout(800)
    pg.evaluate("()=>{ iniciaPlayer0(treino(S.week||1,S.sess||1,false),'corrida'); }"); pg.wait_for_timeout(600)
    pg.screenshot(path='1.png')
    pg.evaluate("()=>{ window.__orig=Date.now; }")
    pg.wait_for_timeout(8600); pg.screenshot(path='2.png')
    print('bolso on:', pg.evaluate("()=>bolsoOn"))
    # toque rápido não sai
    pg.mouse.click(200,400); pg.wait_for_timeout(300); print('após toque rápido:', pg.evaluate("()=>bolsoOn"))
    pg.mouse.move(200,400); pg.mouse.down(); pg.wait_for_timeout(800); pg.screenshot(path='3.png'); pg.wait_for_timeout(900); pg.mouse.up()
    print('após segurar:', pg.evaluate("()=>bolsoOn"), 'video:', pg.evaluate("()=>!!nsv && !nsv.paused"))
    print(errs)
    b.close()
