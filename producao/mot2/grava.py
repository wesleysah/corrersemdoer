"""Motion da Técnica v2: cartões lado a lado, narração calma. uso: python3 grava.py [t ...] (provas) | FAIXA=a,b python3 grava.py"""
import sys, os, json, shutil
from playwright.sync_api import sync_playwright
T = json.load(open('/home/claude/mot2/tempo.json'))
FPS = 30; DUR = T['dur']
PROVA = [float(x) for x in sys.argv[1:]]
OUT = '/home/claude/mot2/prova/' if PROVA else os.environ.get('OUTDIR','/home/claude/mot2/f/')
FAIXA = [int(x) for x in os.environ.get('FAIXA', '').split(',') if x]
if PROVA or not FAIXA: shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT, exist_ok=True)

SETUP = r'''()=>{
  window.__E=x=>x<=0?0:x>=1?1:1-Math.pow(1-x,3);
  window.__IO=x=>x<=0?0:x>=1?1:(x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2);
  window.__B=x=>{ if(x<=0) return 0; if(x>=1) return 1; const c1=1.7,c3=c1+1; return 1+c3*Math.pow(x-1,3)+c1*Math.pow(x-1,2); };
  document.querySelectorAll('svg').forEach(s=>{ try{s.pauseAnimations()}catch(e){} });
  window.__h=[...document.querySelectorAll('#trilho .item')].map(e=>e.offsetHeight);
  // joelho do boneco da abertura
  const s=document.getElementById('rIntro');
  const ps=[...s.querySelectorAll('path')].filter(p=>p.getAttribute('stroke')=='#F2BE96' && /^M\s*-?[\d.]+\s+-9[0-9]/.test(p.getAttribute('d')||''));
  const p=ps[ps.length-1]; const n=p.getAttribute('d').match(/-?[\d.]+/g).map(Number);
  const g=document.createElementNS('http://www.w3.org/2000/svg','g');
  g.innerHTML='<circle r="22" fill="none" stroke="#FF6B2C" stroke-width="5"/><circle r="34" fill="none" stroke="#FF6B2C" stroke-width="3" opacity=".5"/>';
  p.parentNode.appendChild(g);
  window.__k={p,L:Math.hypot(n[2]-n[0],n[3]-n[1]),g};
  const lq=document.querySelector('#leque .lq'); window.__lh=lq.offsetHeight;
}'''

FRAME = r'''([t,T])=>{
  const E=__E, IO=__IO, B=__B, $=id=>document.getElementById(id);
  const cl=(x,a,b)=>Math.max(a,Math.min(b,x));
  document.querySelectorAll('svg').forEach(s=>{ try{ if(!s.ownerSVGElement) s.setCurrentTime(t); }catch(e){} });
  const D=T.dicas, I=T.intro;
  // ---------- trilho ----------
  let pos=0; D.forEach(d=>{ pos+=IO((t-(d.nome-0.85))/0.8); });
  const sai=IO((t-(T.app-0.7))/0.6);
  const itens=[...document.querySelectorAll('#trilho .item')];
  itens.forEach((el,i)=>{ const x=(i==0?30:15)+(i-pos)*340; const y=(i==0?392:350)-__h[i]/2 - 70*sai;
    const pul = i>0 ? 1+0.014*Math.sin(t*2*Math.PI/2.6) : 1;
    el.style.transform=`translate(${x.toFixed(2)}px,${y.toFixed(2)}px) scale(${(0.86*pul).toFixed(5)})`; el.style.opacity = i==6 ? (1-sai).toFixed(3) : 1;
    el.style.visibility = Math.abs(i-pos)<1.2 ? 'visible':'hidden'; });
  // ---------- fundo alternado + logo pequena ----------
  // cortina: o fundo novo entra pela direita junto com o cartão
  const fi=Math.floor(pos+1e-6), fp=pos-fi; const laranjaAgora=fi%2==1;
  const fL=$('fL'); fL.style.opacity=1;
  if(fp<1e-4){ fL.style.clipPath = laranjaAgora ? 'inset(0 0 0 0)' : 'inset(0 0 0 100%)'; }
  else if(!laranjaAgora){ fL.style.clipPath=`inset(0 0 0 ${((1-fp)*100).toFixed(2)}%)`; }
  else { fL.style.clipPath=`inset(0 ${(fp*100).toFixed(2)}% 0 0)`; }
  const L = fp<1e-4 ? (laranjaAgora?1:0) : (laranjaAgora?1-fp:fp);
  const mo=(1-IO((t-(T.fecho-0.7))/0.5))*IO((t-(D[0].nome-0.4))/0.5);
  $('miniA').style.opacity=((1-L)*mo).toFixed(3); $('miniL').style.opacity=(L*mo).toFixed(3);
  // ---------- abertura ----------
  const oi=B((t-(I[0]-0.08))/0.4)*(1-E((t-(I[2]-0.2))/0.3));
  $('oi').style.transform=`scale(${oi.toFixed(4)})`;
  const k=__k, kp=k.p.getPointAtLength(k.L);
  const ka=E((t-I[1])/0.3)*(1-E((t-(I[2]+0.3))/0.4)); const pul=1+0.12*Math.sin((t-I[1])*7);
  k.g.setAttribute('transform',`translate(${kp.x.toFixed(2)} ${kp.y.toFixed(2)}) scale(${(pul*(0.6+0.4*ka)).toFixed(3)})`); k.g.setAttribute('opacity',ka.toFixed(3));
  const tw=[0,0.28,0.48,0.78,0.92]; const tsai=E((t-(D[0].nome-0.85))/0.5);
  document.querySelectorAll('#titulo .w').forEach((s,i)=>{ const q=B((t-(0.0+tw[i]*0.5))/0.45);
    s.style.opacity=(cl(q*1.5,0,1)*(1-tsai)).toFixed(3); s.style.transform=`translateY(${((1-q)*22-16*tsai).toFixed(2)}px)`; });
  // ---------- cartões: errado -> certo ----------
  itens.slice(1).forEach((c,i)=>{ const d=D[i];
    const ex=E((t-(d.errado-0.55))/0.45), ck=E((t-(d.certo-0.55))/0.45);
    const no=c.querySelector('.tc-fig.no'), ok=c.querySelector('.tc-fig.ok');
    const mx=B((t-(d.errado-0.55))/0.4), mk=B((t-(d.certo-0.55))/0.4);
    no.querySelector('.tc-marca').style.transform=`scale(${mx.toFixed(4)})`;
    ok.querySelector('.tc-marca').style.transform=`scale(${mk.toFixed(4)})`;
    const sNo=1+0.06*ex-0.1*ck, oNo=1-0.45*ck;
    const sOk=1-0.05*ex+0.11*ck, oOk=1-0.5*ex+0.5*ck;
    no.style.transform=`scale(${sNo.toFixed(4)})`; no.style.opacity=oNo.toFixed(3); no.style.filter=`saturate(${(1-0.6*ck).toFixed(3)})`;
    ok.style.transform=`scale(${sOk.toFixed(4)})`; ok.style.opacity=oOk.toFixed(3); ok.style.filter=`saturate(${(1-0.6*ex+0.6*ck).toFixed(3)})`;
    no.style.zIndex = ck>0.5?1:2; ok.style.zIndex = ck>0.5?2:1; no.style.position=ok.style.position='relative';
    const fr=c.querySelector('.tc-frase'), q=E((t-(d.certo+0.15))/0.6);
    fr.style.opacity=q.toFixed(3); fr.style.transform=`translateY(${((1-q)*10).toFixed(2)}px)`;
  });
  // ---------- fechamento ----------
  const lg=$('logo'), lgi=B((t-(T.fecho-0.45))/0.6);
  lg.style.opacity=cl(lgi*1.5,0,1).toFixed(3);   const fx=IO((t-(T.fecho-0.6))/0.7);
  const LQ=T.app-0.35;
  const lq=$('leque'); lq.style.opacity = t>=LQ ? (1-fx).toFixed(3):0;
  const lt=432-__lh/2;
  [...lq.querySelectorAll('.lq')].forEach((c,i)=>{ const j=[-1,1,0][i]; const q=B((t-LQ-0.1*Math.abs(j))/0.7);
    c.style.zIndex=j==0?3:1; const fl=Math.sin((t-LQ)*1.4+i)*2;
    c.style.transform=`translate(${(j*60*q).toFixed(2)}px,${(lt-250+(1-q)*520+Math.abs(j)*18*q+fl+fx*260).toFixed(2)}px) rotate(${(j*9*q).toFixed(2)}deg) scale(0.52)`; });
  const se=$('selo'), ps=B((t-(T.bonus_palavra-0.12))/0.4);
  se.style.top='282px';
  se.style.transform=`translate(-50%,-50%) rotate(-7deg) scale(${(t<T.bonus_palavra-0.12?0:(1.8-0.8*ps)).toFixed(4)})`;
  se.style.opacity=(t<T.bonus_palavra-0.12?0:cl((t-(T.bonus_palavra-0.12))/0.1,0,1)*(1-fx)).toFixed(3);
  se.style.marginTop=(fx*260).toFixed(1)+'px';
  // fechamento: logo no centro, frase e botão
  const lc=1;
  lg.style.transform=`translateX(-50%) translateY(${((1-lgi)*-20+lc*92).toFixed(2)}px) scale(${((0.9+0.1*lgi)*(1+0.3*lc)).toFixed(4)})`;
  const tg=$('tag'), tq=E((t-(T.zero-0.1))/0.6);
  tg.style.opacity=tq.toFixed(3); tg.style.transform=`translateY(${(60+(1-tq)*14).toFixed(2)}px)`;
  const sd=tg.querySelector('b'), sq=B((t-(T.semdor-0.05))/0.45); sd.style.display='inline-block'; sd.style.opacity=cl(sq*1.5,0,1); sd.style.transform=`scale(${(0.6+0.4*sq).toFixed(3)})`;
  const bt=$('bot'), bq=B((t-(T.toca-0.1))/0.5), pu=t>T.toca+0.6?1+0.04*Math.sin((t-T.toca)*5):1;
  bt.style.transform=`translateX(-50%) translateY(70px) scale(${(bq*pu).toFixed(4)})`;
}'''

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 360, 'height': 640}, device_scale_factor=3)
    pg.goto('file:///home/claude/mot2/p.html'); pg.wait_for_timeout(800)
    pg.evaluate(SETUP)
    if os.environ.get('FUNDO')=='creme':
        pg.add_style_tag(content='#fA,#fL,.mini{display:none!important} html,body{background:#FBF8F0!important}')
    if PROVA:
        for t in PROVA:
            pg.evaluate(FRAME, [t, T]); pg.screenshot(path=f'{OUT}{t:06.2f}.png')
    else:
        for k in (range(*FAIXA) if FAIXA else range(int(DUR * FPS))):
            pg.evaluate(FRAME, [k / FPS, T])
            pg.screenshot(path=f'{OUT}{k:04d}.jpg', type='jpeg', quality=92)
    b.close()
print('ok')
