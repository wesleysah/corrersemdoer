import json, sys
sys.argv=['x']
exec(open('cap_mov.py').read().split("if __name__ == '__main__':")[0])
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); c=b.new_context(viewport={'width':393,'height':852},device_scale_factor=3,is_mobile=True)
    c.add_init_script("localStorage.setItem('csd_app_v1',%s)"%json.dumps(json.dumps(st)))
    pg=c.new_page(); pg.goto('file:///tmp/mov.html'); pg.wait_for_timeout(500); pg.evaluate(CTRL)
    pg.evaluate("()=>go('hoje')"); pg.wait_for_timeout(700); pg.evaluate("t=>window.__T(t)",0.2)
    info=pg.evaluate("""()=>{const svgs=[...document.querySelectorAll('svg')].filter(s=>(s.getAttribute('aria-label')||'').match(/corr/i)||s.innerHTML.includes('M 36 -180'));
      const s=svgs[0]; const r=s.getBoundingClientRect(); s.style.visibility='hidden'; return {n:svgs.length,box:[r.left,r.top,r.width,r.height],vb:s.getAttribute('viewBox'),cls:s.parentElement.className}}""")
    print(info)
    pg.screenshot(path='/home/claude/anim/hoje_sem.jpg',type='jpeg',quality=92)
    json.dump(info,open('/home/claude/anim/hero_info.json','w'))
