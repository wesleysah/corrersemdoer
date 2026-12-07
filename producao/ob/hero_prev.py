import re,pathlib,subprocess,os
from playwright.sync_api import sync_playwright
src=pathlib.Path('/home/claude/corrersemdoer/index.html').read_text()
src=re.sub(r'<link[^>]*fonts.googleapis[^>]*>','',src)
pathlib.Path('/home/claude/corrersemdoer/_lp.html').write_text(src)
os.makedirs('hf',exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); c=b.new_context(viewport={'width':393,'height':852},device_scale_factor=2,is_mobile=True)
    pg=c.new_page(); pg.goto('file:///home/claude/corrersemdoer/_lp.html'); pg.wait_for_timeout(1200)
    for k in range(120):
        t=k/30
        pg.evaluate("t=>{document.getAnimations().forEach(a=>{a.pause();a.currentTime=t*1000}); document.querySelectorAll('svg').forEach(s=>{try{if(!s.ownerSVGElement){s.pauseAnimations();s.setCurrentTime(t)}}catch(e){}})}",t)
        pg.screenshot(path=f'hf/{k:03d}.jpg',type='jpeg',quality=90)
    pg.evaluate("scrollTo(0,document.querySelector('.sem-min').getBoundingClientRect().top+scrollY-120)"); pg.wait_for_timeout(200)
    pg.screenshot(path='/home/claude/trk/sem2.png')
    b.close()
os.remove('/home/claude/corrersemdoer/_lp.html')
subprocess.run(['ffmpeg','-v','error','-y','-framerate','30','-i','hf/%03d.jpg','-c:v','libx264','-pix_fmt','yuv420p','-crf','20','-vf','scale=786:-2','/home/claude/topo-pagina-animado.mp4'],check=True)
