from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for w in (320,375,430):
        pg=b.new_page(viewport={'width':w,'height':760},device_scale_factor=2)
        pg.goto('file:///home/claude/corrersemdoer/app/index.html'); pg.wait_for_timeout(600)
        pg.evaluate("()=>{ iniciaPlayer0(treino(S.week||1,S.sess||1,false),'corrida'); }"); pg.wait_for_timeout(400)
        print(w, pg.evaluate("()=>{const e=document.querySelector('.pbolso'); return Math.round(e.getBoundingClientRect().height/parseFloat(getComputedStyle(e).lineHeight))}"))
        pg.close()
    b.close()
