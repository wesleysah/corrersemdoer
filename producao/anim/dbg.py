import json,sys
sys.argv=['x','none']
src=None
exec(open('cap_mov.py').read().split("if __name__ == '__main__':")[0])
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); c=b.new_context(viewport={'width':393,'height':852},device_scale_factor=3,is_mobile=True)
    c.add_init_script("localStorage.setItem('csd_app_v1',%s)"%json.dumps(json.dumps(st)))
    pg=c.new_page(); pg.goto('file:///tmp/mov.html'); pg.wait_for_timeout(500); pg.evaluate(CTRL)
    print(pg.evaluate('()=>[typeof window.__T, typeof window.__evoIni]'))
    pg.evaluate("()=>go('evolucao')"); pg.wait_for_timeout(500)
    print(pg.evaluate("()=>{try{window.__evoIni(); return typeof window.__evo}catch(e){return 'ERR '+e.message}}"))
    print(pg.evaluate("()=>location.href"))
