"""Grava o motion da Técnica (9:16, 1080x1920) quadro a quadro.
uso: python3 grava.py [t1 t2 ...]  -> só prova nesses instantes (PNG em prova/)"""
import sys, os, shutil
from playwright.sync_api import sync_playwright
import json
D = json.load(open('/home/claude/mot/dicas.json')); FIM = D['fim']
SK = 2.6; FPS = 30; DUR = round(0.4 + (FIM - SK) + 9.8, 2)
PROVA = [float(x) for x in sys.argv[1:]]
OUT = '/home/claude/mot/prova/' if PROVA else os.environ.get('OUTDIR', '/home/claude/mot/f/')
FAIXA = [int(x) for x in os.environ.get('FAIXA','').split(',') if x]
if not FAIXA and not os.environ.get('OUTDIR'): shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT, exist_ok=True)

SETUP = r'''()=>{
  const E=x=>x<=0?0:x>=1?1:1-Math.pow(1-x,3);
  const IO=x=>x<=0?0:x>=1?1:(x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2);
  const B=x=>{ if(x<=0) return 0; if(x>=1) return 1; const c1=2.0,c3=c1+1; return 1+c3*Math.pow(x-1,3)+c1*Math.pow(x-1,2); };
  window.__E=E; window.__IO=IO; window.__B=B;
  // perna da frente de cada boneco (para achar o joelho)
  window.__perna={};
  document.querySelectorAll('.rsvg').forEach(s=>{
    s.pauseAnimations();
    const ps=[...s.querySelectorAll('path')].filter(p=>p.getAttribute('stroke')=='#F2BE96' && /^M\s*-?[\d.]+\s+-9[0-9]/.test(p.getAttribute('d')||''));
    const p=ps[ps.length-1]; const n=(p.getAttribute('d').match(/-?[\d.]+/g)||[]).map(Number);
    const L=Math.hypot(n[2]-n[0],n[3]-n[1]);
    const an=s.querySelector('animate[attributeName="d"]'); const dur=an?parseFloat(an.getAttribute('dur')):0.56;
    const g=document.createElementNS('http://www.w3.org/2000/svg','g');
    g.innerHTML=document.querySelector('#dor svg').innerHTML+'<circle class="c0" r="1" fill="none"/>';
    g.setAttribute('opacity','0'); p.parentNode.appendChild(g);
    window.__perna[s.dataset.k]={p,L,dur,svg:s,g};
  });
  window.__kz=null;
}'''

FRAME = r'''(tt)=>{
  const [t, vn, FIM]=tt;
  const E=__E, IO=__IO, B=__B, O=0.4, v=t-O, F0=29.95, f=t-F0;
  const cl=(x,a,b)=>Math.max(a,Math.min(b,x));
  const $=id=>document.getElementById(id);
  // ---------- tempo do boneco (corre, desacelera, congela, volta) ----------
  const a=3.2, b=4.32, r0=6.88;
  let rt = Math.min(vn,a) + 0.45*cl(vn-a,0,b-a) + Math.max(0,vn-r0);
  rt += 2; // começa no meio do passo
  // ---------- dicas ----------
  const tips=[
   {n:'Passada', s:10.8, x:11.752, sw:15.885, k:16.265, w:'longo', r:'certo'},
   {n:'Postura', s:19.034, x:19.922, sw:21.774, k:22.154, w:'curvado', r:'certo'},
   {n:'Pisada', s:24.613, x:25.492, sw:28.789, k:29.169, w:'pesado', r:'certo'},
   {n:'Braços', s:31.805, x:32.794, sw:35.682, k:36.062, w:'duros', r:'certo'},
   {n:'Ritmo dos passos', s:38.594, x:39.991, sw:42.506, k:42.886, w:'lento', r:'curto'},
   {n:'Teste da fala', s:45.145, x:46.288, sw:49.495, k:49.875, w:'ofegante', r:'conversa'}
  ];
  let ti=-1; tips.forEach((p,i)=>{ if(vn>=p.s-0.0001) ti=i; });
  const fimDicas=FIM;
  // variante visível
  let key='pesado', prevKey=null, sw=null;
  if(ti>=0 && vn<fimDicas){ const p=tips[ti]; key = vn<p.sw? p.w : p.r; sw=p.sw; }
  if(vn>=fimDicas) key='certo';
  document.querySelectorAll('.rv').forEach(d=>{ d.style.opacity = d.id=='r_'+key ? 1 : 0; });
  // relógio de todos os bonecos
  document.querySelectorAll('.rsvg').forEach(s=>{ s.setCurrentTime(rt); });

  // ---------- fundo: laranja (dor) -> azul ----------
  const ais=[0.16,1.04,2.08];
  let ai=0; ais.forEach(x=>{ const d=v-x; if(d>=0&&d<0.5) ai=Math.max(ai,Math.exp(-d/0.12)); });
  $('bgO').style.background = ai>0.02 ? `color-mix(in srgb, #FF6B2C ${Math.round(ai*100)}%, #E24A15)` : '#E24A15';
  $('bgA').style.display='none';
  $('flash').style.opacity = cl(0.55*(1-(v-4.32)/0.25),0,0.55)*(v>=4.32?1:0) + cl(0.35*(1-(f-4.6)/0.2),0,.35)*(f>=4.6?1:0);

  // ---------- tremida (pisadas pesadas e "ai") ----------
  const pk=__perna[key]; const per=pk.dur/2; const ph=((rt%per)+per)%per;
  let A=0;
  if(v<4.32) A=5; else if(v>=r0 && v<10.9) A=3.5;
  if(ti==2 && vn<tips[2].sw && vn>=tips[2].s) A=7;
  let sh = A*Math.exp(-ph/0.06)*Math.sin(ph*95);
  sh += ai*9*Math.sin(v*70);
  $('mundo').style.transform=`translate(${(sh*0.35).toFixed(2)}px,${sh.toFixed(2)}px)`;

  // ---------- palco ----------
  const pIn=B((v-4.4)/0.45), pOut=IO((v-27.0)/0.35);
  const palco=$('palco');
  palco.style.transform=`scale(${(pIn*(1-pOut)).toFixed(4)})`;
  let tint='#FBF8F0';
  if(ti>=0 && vn<fimDicas){ const p=tips[ti]; tint = vn<p.sw ? '#FFE3D6' : '#FFF3C4'; }
  palco.style.background=tint;

  // ---------- joelho (dor + zoom) ----------
  const ctm=pk.p.getCTM(); const kp=pk.p.getPointAtLength(pk.L);
  const KX=kp.x*ctm.a+kp.y*ctm.c+ctm.e, KY=kp.x*ctm.b+kp.y*ctm.d+ctm.f;
  let kx=45+KX*0.9, ky=180+KY*0.9;
  const pulsos=[0.16,1.04,2.08,5.04,5.36,6.12,9.88,10.4];
  let dp=0; pulsos.forEach(x=>{ const d=v-x; if(d>=0&&d<0.6) dp=Math.max(dp, d); });
  let dorS=0, dorO=0;
  pulsos.forEach(x=>{ const d=v-x; if(d>=0&&d<0.55){ const s=0.6+0.7*E(d/0.3); const o=1-E((d-0.15)/0.4); if(o>dorO){dorO=o;dorS=s;} } });
  if(v>=5.0 && v<6.9) { dorO=Math.max(dorO,0.55+0.25*Math.sin(v*12)); dorS=Math.max(dorS,1); }
  const escH = v<4.32 ? 1.18 : 1+0.18*(1-IO((v-4.32)/0.4));
  { const S=escH; kx=180+(kx-180)*S; ky=468+(ky-468)*S; }
  window.__escH=escH;
  $('dor').style.display='none';
  Object.values(__perna).forEach(o=>o.g.setAttribute('opacity','0'));
  pk.g.setAttribute('transform',`translate(${kp.x.toFixed(2)} ${kp.y.toFixed(2)}) scale(${(dorS*0.85).toFixed(3)})`); pk.g.setAttribute('opacity',dorO.toFixed(3));
  if(v>=4.75 && __kz===null){ $('cam').style.transform='none'; const rc=pk.g.querySelector('.c0').getBoundingClientRect(); window.__kz=[rc.left+rc.width/2, rc.top+rc.height/2]; }
  const zin=IO((v-5.0)/0.6), zout=IO((v-6.75)/0.55); const z=zin*(1-zout);
  // ---------- troca entre dicas (chicote lateral) ----------
  let wx=0, vel=0;
  tips.forEach((p,i)=>{ if(i==0) return; const d=vn-p.s;
    if(d>=-0.22&&d<0){ const q=E((d+0.22)/0.22); wx=-420*q; vel=12; }
    if(d>=0&&d<0.3){ const q=E(d/0.3); wx=420*(1-q); vel=Math.max(vel,12*(1-q)); } });
  // ---------- efeitos por dica ----------
  let fx=0, rot=0, sy=1;
  if(ti==0 && vn>=tips[0].x+0.5 && vn<tips[0].x+1.3){ const d=vn-tips[0].x-0.5; fx=-22*Math.exp(-d/0.18)*Math.cos(d*18); rot=-7*Math.exp(-d/0.2); }
  // troca errado -> certo: encolhe e volta com mola
  let sq=1;
  if(sw!==null){ const d=vn-sw; if(d>-0.1&&d<0) sq=1-0.14*E((d+0.1)/0.1); else if(d>=0&&d<0.5) sq=0.86+0.14*B(d/0.45); }
  if(ti==1){ const d=vn-tips[1].sw; if(d>-0.12&&d<0) sy=1-0.1*E((d+0.12)/0.12); else if(d>=0&&d<0.6) sy=0.9+0.1*B(d/0.5)+0.08*Math.sin(cl(d/0.6,0,1)*Math.PI); }
  // final: corre solto, depois sai correndo pela direita
  let ex=0, escF=1;
  if(v>=27.0){ escF=1+0.1*IO((v-27.0)/0.5); }
  const saida=E((v-29.15)/0.5); ex=440*saida*saida;
  $('runners').style.transform=`translateX(${(fx+ex).toFixed(2)}px) rotate(${rot.toFixed(2)}deg) scale(${(sq*escF*__escH).toFixed(4)},${(sq*sy*escF*__escH).toFixed(4)})`;
  // câmera
  const [zx,zy]=__kz||[kx,ky];
  const cam=$('cam'); cam.style.transformOrigin=`${zx}px ${zy}px`;
  cam.style.transform=`translate(${((180-zx)*z+wx).toFixed(2)}px,${((330-zy)*z).toFixed(2)}px) scale(${(1+0.8*z).toFixed(4)})`;
  cam.style.filter = vel>0.5 ? `blur(${(vel*0.35).toFixed(2)}px)` : 'none';
  // selos ✕ / ✓
  let bx=0, bk=0;
  if(ti>=0 && vn<fimDicas){ const p=tips[ti];
    bx = B((vn-p.x)/0.35) * (1-E((vn-p.sw+0.05)/0.18));
    bk = B((vn-p.k)/0.35);
    const prox=tips[ti+1]; if(prox && vn>prox.s-0.25) { bk*=1-E((vn-(prox.s-0.25))/0.2); }
    if(vn>FIM-0.2) bk*=1-E((vn-(FIM-0.2))/0.2);
  }
  $('bx').style.transform=`scale(${bx.toFixed(4)}) rotate(${(-12*(1-bx)).toFixed(2)}deg)`;
  $('bk').style.transform=`scale(${bk.toFixed(4)}) rotate(${(-12*(1-bk)).toFixed(2)}deg)`;

  // ---------- títulos ----------
  const tw=[6.88,7.28,7.44,7.72,7.84];
  const sai=E((v-10.5)/0.35);
  document.querySelectorAll('#titulo .w').forEach((s,i)=>{ const q=B((v-tw[i]+0.06)/0.42);
    s.style.opacity=(cl(q*1.6,0,1)*(1-sai)).toFixed(3); s.style.transform=`translateY(${((1-q)*28-18*sai).toFixed(2)}px)`; });
  const dica=$('dica');
  if(ti>=0 && vn<fimDicas+0.4){ const nm=tips[ti].n, dl=nm=='Ritmo dos passos'; dica.firstChild.innerHTML=dl?'Ritmo<br>dos passos':nm; dica.style.fontSize='34px'; dica.style.top=dl?'96px':'118px';
    const q0=ti==0?B((vn-tips[0].s+0.05)/0.45):1; const so=1-E((vn-(FIM-0.1))/0.3);
    dica.style.opacity=(cl(q0*1.5,0,1)*so).toFixed(3);
    dica.style.transform=`translate(${wx.toFixed(2)}px,${((1-q0)*24).toFixed(2)}px)`;
    dica.style.filter=cam.style.filter;
  } else dica.style.opacity=0;

  // ---------- linhas de velocidade ----------
  const ln=$('linhas'); ln.style.opacity=(E((v-27.0)/0.4)*(1-E((v-29.4)/0.4))*1).toFixed(3);
  ln.querySelectorAll('i').forEach((el,i)=>{ const w=60+(i*37)%90; const x=((i*131 - t*620)%(360+w+40)+(360+w+40))%(360+w+40)-w-20; el.style.left=x.toFixed(1)+'px'; });

  // ---------- logo: balão "nem doeu!" e depois as palavras ----------
  const lg=$('logo'), bal=lg.querySelector('.bal'), la=lg.querySelector('.a'), lb=lg.querySelector('.b');
  const pb=B((v-28.37)/0.45);
  bal.style.opacity=cl(pb*2,0,1); bal.style.transform=`translateX(calc(-50% - .49em)) rotate(-2.5deg) scale(${pb.toFixed(4)})`;
  const wa=B((v-29.35)/0.5), wb=B((v-29.5)/0.5);
  la.style.opacity=cl(wa*1.6,0,1); la.style.transform=`translateY(${((1-wa)*40).toFixed(2)}px)`;
  lb.style.opacity=cl(wb*1.6,0,1); lb.style.transform=`translateY(${((1-wb)*40).toFixed(2)}px)`;
  // posição: balão sobre a cabeça -> centro -> topo
  const desce=IO((v-29.3)/0.55), sobe=IO((f-0.0)/0.6);
  const cg=IO((f-5.35)/0.6);                    // no fechamento a logo desce e cresce um pouco
  const topo = 112 + (222-112)*desce + (62-222)*sobe + 78*cg;
  const esc = 1 - 0.38*sobe + 0.18*cg;
  lg.style.top=topo.toFixed(2)+'px'; lg.style.transform=`translateX(-50%) scale(${esc.toFixed(4)})`;
  lg.style.display = v>=28.2 ? 'inline-flex' : 'none';

  // ---------- celular (app) ----------
  const cel=$('cel'); const ci=B((f-0.12)/0.75), co=IO((f-2.6)/0.45);
  cel.style.opacity = f>0 ? 1 : 0;
  cel.style.top=(214 + (1-ci)*520 + co*520 + Math.sin(f*2.2)*4).toFixed(2)+'px';
  cel.style.transform=`rotate(${((1-ci)*8 - co*6).toFixed(2)}deg)`;
  cel.style.display = f>-0.1 && f<3.4 ? 'block':'none';

  // ---------- leque de cartões + selo BÔNUS ----------
  const lq=$('leque'); lq.style.opacity = f>=2.7 ? 1 : 0;
  lq.querySelectorAll('svg').forEach(sv=>{ if(!sv.ownerSVGElement){ try{ sv.pauseAnimations(); sv.setCurrentTime(Math.max(0,f-2.7)); }catch(e){} } });
  const cs=[...lq.querySelectorAll('.tc-card')];
  const ord=[0,2,1];
  cs.forEach((c,i)=>{ const j=[-1,1,0][i]; const q=B((f-2.75-0.08*Math.abs(j)-0.02*i)/0.6);
    const fl=Math.sin((f-3)*1.6+i)*2;
    c.style.zIndex = j==0?3:1;
    c.style.transform=`translate(${(j*66*q).toFixed(2)}px,${((1-q)*480 + Math.abs(j)*16*q + fl).toFixed(2)}px) rotate(${(j*10*q).toFixed(2)}deg) scale(0.68)`; });
  const se=$('selo'); const ps=B((f-4.6)/0.4);
  se.style.transform=`translate(-50%,-50%) rotate(-7deg) scale(${(f<4.6?0:(2.3-1.15*ps)).toFixed(4)})`;
  se.style.opacity = f<4.6?0:cl((f-4.6)/0.1,0,1);
  const sai2=IO((f-5.35)/0.45);                  // cartões e selo descem e somem
  if(sai2>0){ lq.style.opacity=(1-sai2).toFixed(3); lq.style.transform=`translateY(${(sai2*160).toFixed(1)}px)`;
    se.style.opacity=(1-sai2).toFixed(3); }
  const cq=B((f-5.55)/0.5); const ct=$('cta'); ct.style.opacity=cl(cq*1.5,0,1).toFixed(3); ct.style.transform=`translateY(${((1-cq)*26).toFixed(2)}px)`;
  const bq=B((f-5.8)/0.5), pu=f>6.4?1+0.04*Math.sin((f-6.4)*5):1;
  $('bot').style.transform=`translateX(-50%) scale(${(bq*pu).toFixed(4)})`;
}'''

def arg(tn):
    u = tn - 0.4 + SK                               # relógio das dicas (igual ao antigo antes delas)
    if u < 10.95: vo = u
    elif u < FIM: vo = 10.95
    else: vo = u - FIM + 27.05
    return [vo + 0.4, u, FIM]

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 360, 'height': 640}, device_scale_factor=3)
    pg.goto('file:///home/claude/mot/p.html'); pg.wait_for_timeout(800)
    pg.evaluate(SETUP)
    if PROVA:
        # passa por todos os quadros até cada instante (o estado do zoom depende do caminho)
        for t in PROVA:
            pg.evaluate(FRAME, [5.2, 4.8, FIM]) if t > 3.2 else None
            pg.evaluate(FRAME, arg(t))
            pg.screenshot(path=f'{OUT}{t:06.2f}.png')
    else:
        pg.evaluate(FRAME, [5.2, 4.8, FIM])
        for k in (range(*FAIXA) if FAIXA else range(int(DUR * FPS))):
            pg.evaluate(FRAME, arg(k / FPS))
            pg.screenshot(path=f'{OUT}{k:04d}.jpg', type='jpeg', quality=92)
    b.close()
print('ok')
