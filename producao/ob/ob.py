import re,json,pathlib
from playwright.sync_api import sync_playwright
src=pathlib.Path('/home/claude/corrersemdoer/app/index.html').read_text()
src=re.sub(r'<link href="https://fonts.googleapis.com[^>]*>','',src).replace('</style>',":root{--st:59px!important;--sb:34px!important}body,button,input{font-family:'Poppins',Arial,sans-serif!important}</style>",1)
CSS_COMUM='''
.lgo{display:inline-flex;flex-direction:column;align-items:center;font-weight:800;letter-spacing:-.05em;line-height:.84;font-size:22px;position:relative}
.lgo .a{font-size:1.527em}.lgo .bal{position:relative;align-self:center;margin:0 0 7px 22px;background:#FFFDF8;color:var(--azul);border:2.5px solid var(--azul);border-radius:999px;font-size:11px;letter-spacing:-.02em;padding:4px 10px 5px;transform:rotate(-5deg)}
.lgo .bal:after{content:'';position:absolute;left:44%;bottom:-7px;width:10px;height:10px;background:#FFFDF8;border-right:2.5px solid var(--azul);border-bottom:2.5px solid var(--azul);transform:rotate(45deg)}
.fala{position:relative;display:inline-block;background:#FFFDF8;color:var(--azul);border:3px solid var(--azul);border-radius:22px;padding:10px 18px;font-weight:800;font-size:19px;letter-spacing:-.02em;box-shadow:4px 4px 0 var(--azul)}
.fala:after{content:'';position:absolute;left:50%;bottom:-10px;width:16px;height:16px;margin-left:-8px;background:#FFFDF8;border-right:3px solid var(--azul);border-bottom:3px solid var(--azul);transform:rotate(45deg)}
'''
A=CSS_COMUM+'''
.obA{min-height:100vh;display:flex;flex-direction:column;background:var(--creme)}
.obA .palco{position:relative;flex:1;background:var(--laranja);overflow:hidden;display:flex;flex-direction:column;align-items:center;padding:calc(18px + var(--st)) 24px 54px}
.obA .palco:before{content:'';position:absolute;inset:-50%;background:repeating-conic-gradient(from 0deg at 50% 58%,rgba(255,255,255,.07) 0 7.5deg,transparent 7.5deg 15deg)}
.obA .lgo{color:var(--creme)}.obA .lgo .b{color:#FFE14A}
.obA .fala{margin-top:26px;z-index:1}
.obA .art{width:190px;margin-top:20px;z-index:1;transform-origin:50% 90%;animation:balanca 1.6s ease-in-out infinite alternate}
.obA .folha{background:var(--creme);border-radius:30px 30px 0 0;margin-top:-30px;position:relative;padding:28px 36px calc(26px + var(--sb));text-align:center}
.obA h1{font-size:25px;line-height:1.12;color:var(--azul);letter-spacing:-.03em;max-width:260px;margin:0 auto}
.obA .sub{margin:10px auto 0;font-size:14.5px;max-width:250px}
.obA .btn{margin-top:22px}.obA .ouvir{margin-top:12px}
'''
B=CSS_COMUM+'''
.obB{min-height:100vh;background:var(--creme);display:flex;flex-direction:column;align-items:center;padding:calc(20px + var(--st)) 36px calc(26px + var(--sb));text-align:center}
.obB .lgo{color:var(--laranja)}.obB .lgo .b{color:var(--azul)}
.obB .cena{position:relative;margin-top:34px;width:270px;height:300px;display:flex;align-items:flex-end;justify-content:center}
.obB .cena:before{content:'';position:absolute;left:15px;right:15px;bottom:6px;height:240px;border-radius:50%;background:#FFE7A0}
.obB .art{width:178px;position:relative;transform-origin:50% 90%;animation:balanca 1.6s ease-in-out infinite alternate}
.obB .fala{position:absolute;top:-6px;right:-14px;font-size:16px;transform:rotate(4deg);z-index:2}
.obB .fala:after{left:24%}
.obB h1{margin-top:26px;font-size:25px;line-height:1.12;color:var(--azul);letter-spacing:-.03em;max-width:270px}
.obB .sub{margin-top:10px;font-size:14.5px;max-width:250px}
.obB .fim{margin-top:auto;width:100%}
.obB .ouvir{margin-top:12px}
'''
LOGO='<div class="lgo"><span class="bal">nem doeu!</span><span class="a">correr</span><span class="b">sem doer</span></div>'
HA=("'<div class=\"obA\"><div class=\"palco\">"+LOGO+"<div class=\"fala\">Oi! Eu sou o Joelho.</div>'+art('joelho')+'</div>"
    "<div class=\"folha\"><h1>Vou te levar até os 5K sem dor.</h1><p class=\"sub\">Antes, 2 minutinhos pra te conhecer.</p>"
    "<button class=\"btn\" data-act=\"obNext\">Bora começar</button><button class=\"ouvir\" data-act=\"ouveJoelho\">'+ICO_SOM+'Ouvir o Joelho</button></div></div>'")
HB=("'<div class=\"obB\">"+LOGO+"<div class=\"cena\"><div class=\"fala\">Oi! Eu sou o Joelho.</div>'+art('joelho')+'</div>"
    "<h1>Vou te levar até os 5K sem dor.</h1><p class=\"sub\">Antes, 2 minutinhos pra te conhecer.</p>"
    "<div class=\"fim\"><button class=\"btn\" data-act=\"obNext\">Bora começar</button><button class=\"ouvir\" data-act=\"ouveJoelho\">'+ICO_SOM+'Ouvir o Joelho</button></div></div>'")
old=re.search(r"  if\(p===0\) return '.*?';\n",src).group(0)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for nome,css,h in [('A',A,HA),('B',B,HB),('atual','',None)]:
        s=src if h is None else src.replace(old,"  if(p===0) return "+h+";\n").replace('</style>',css+'</style>',1)
        pathlib.Path('/tmp/ob.html').write_text(s)
        c=b.new_context(viewport={'width':393,'height':852},device_scale_factor=3,is_mobile=True)
        pg=c.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(e.message))
        pg.goto('file:///tmp/ob.html'); pg.wait_for_timeout(500)
        pg.evaluate("()=>{OB.passo=0; go('ob')}"); pg.wait_for_timeout(700)
        pg.screenshot(path=f'/home/claude/ob/ob_{nome}.png'); print(nome,errs); c.close()
    b.close()
