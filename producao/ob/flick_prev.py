import re,pathlib,subprocess,os,shutil
from playwright.sync_api import sync_playwright
src=pathlib.Path('/home/claude/corrersemdoer/index.html').read_text()
src=re.sub(r'<link[^>]*fonts.googleapis[^>]*>','',src)
pathlib.Path('/home/claude/corrersemdoer/_lp.html').write_text(src)
shutil.rmtree('ff',ignore_errors=True); os.makedirs('ff')
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); c=b.new_context(viewport={'width':393,'height':852},device_scale_factor=2,is_mobile=True,has_touch=False)
    pg=c.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(e.message)); pg.goto('file:///home/claude/corrersemdoer/_lp.html'); pg.wait_for_timeout(1500)
    h=pg.evaluate('document.documentElement.scrollHeight')
    for y in range(0,h,500): pg.evaluate(f'scrollTo(0,{y})'); pg.wait_for_timeout(80)
    pg.evaluate('scrollTo(0,0)'); pg.wait_for_timeout(500)
    pg.screenshot(path='lp_full.png',full_page=True)
    # topo e vídeo
    pg.evaluate("scrollTo(0,0)"); pg.wait_for_timeout(300); pg.screenshot(path='/home/claude/trk/topo.png')
    pg.evaluate("document.querySelector('.tel-video').scrollIntoView({block:'center'})"); pg.wait_for_timeout(1500); pg.screenshot(path='/home/claude/trk/video.png')
    # pilha: grava arrastes
    pg.evaluate("document.querySelector('[data-flick]').scrollIntoView({block:'center'})"); pg.wait_for_timeout(600)
    r=pg.evaluate("(()=>{const b=document.querySelector('[data-flick]').getBoundingClientRect();return [b.left,b.top,b.width,b.height]})()")
    cx,cy=r[0]+r[2]/2, r[1]+r[3]/2; k=0
    def snap(n=1):
        global k
        for _ in range(n): pg.screenshot(path=f'ff/{k:04d}.jpg',type='jpeg',quality=88); k+=1
    pg.wait_for_timeout(1500); snap(30)
    for rep in range(4):
        pg.mouse.move(cx,cy); pg.mouse.down()
        for i in range(1,13): pg.mouse.move(cx-i*12,cy); snap(1)
        pg.mouse.up(); 
        for _ in range(26): pg.wait_for_timeout(33); snap(1)
    print(errs)
    b.close()
os.remove('/home/claude/corrersemdoer/_lp.html')
subprocess.run(['ffmpeg','-v','error','-y','-framerate','30','-i','ff/%04d.jpg','-c:v','libx264','-pix_fmt','yuv420p','-crf','22','-vf','scale=786:-2','/home/claude/pilha-cards-previa.mp4'],check=True)
