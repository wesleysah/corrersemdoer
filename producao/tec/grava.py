"""Grava o motion da técnica quadro a quadro a partir da própria seção da página."""
import re, pathlib, os, math, subprocess, shutil
from playwright.sync_api import sync_playwright
FPS = 30; DUR = 16.0
OUT = '/home/claude/tec/f/'; shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
src = pathlib.Path('/home/claude/corrersemdoer/index.html').read_text()
src = re.sub(r'<link[^>]*fonts.googleapis[^>]*>', '', src)
pathlib.Path('/home/claude/corrersemdoer/_tec.html').write_text(src)
T0 = 1.6; PASSO = 2.0; N = 6
SETUP = r'''()=>{
  document.querySelectorAll('body > *').forEach(e=>{ if(!e.classList.contains('sec-tecnica') && e.tagName!=='SCRIPT') e.style.display='none'; });
  const sec=document.querySelector('.sec-tecnica');
  sec.querySelector('.eyebrow').remove(); sec.querySelector('.lead').remove(); sec.querySelector('.dica-arrasta').remove();
  document.body.style.background='#E24A15'; document.body.style.margin='0'; document.body.style.padding='0'; document.body.style.maxWidth='none';
  sec.style.cssText='background:#E24A15;height:450px;padding:0;display:flex;align-items:center;justify-content:center;overflow:hidden';
  const w=sec.querySelector('.wrap'); w.style.width='100%'; w.style.justifyContent='center';
  const h=sec.querySelector('h2'); h.style.color='#FBF8F0'; h.style.fontSize='27px'; h.style.maxWidth='none'; h.style.whiteSpace='nowrap'; h.style.margin='0 auto 6px'; h.querySelector('.k').style.color='#FFE14A';
  const words=[]; [...h.childNodes].forEach(n=>{});
  h.innerHTML='<span class="lw">Ninguém</span> <span class="lw">te</span> <span class="lw">ensinou</span><br><span class="k lw" style="color:#FFE14A">a correr.</span>';
  h.querySelectorAll('.lw').forEach(s=>{s.style.display='inline-block'; s.style.willChange='transform';});
  const t=sec.querySelector('.tc-trilho'); t.style.marginTop='20px'; t.style.paddingLeft='15%'; t.style.paddingRight='15%'; t.querySelectorAll('.tc-card').forEach(c=>c.style.flex='0 0 76%'); t.style.overflow='hidden';
  [...t.querySelectorAll('.tc-marca')].forEach(m=>{m.style.transform='scale(0)';});
  const fim=document.createElement('div'); fim.id='fim';
  fim.innerHTML='<div class="lgo" style="font-size:44px"><span class="bal">nem doeu!</span><span class="a">correr</span><span class="b">sem doer</span></div><p style="margin:18px 0 0;color:#FBF8F0;font-size:19px;font-weight:600;line-height:1.35;text-align:center">Aprenda no app.<br><b style="color:#FFE14A">Do zero aos 5K.</b></p>';
  fim.style.cssText='position:fixed;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;opacity:0;pointer-events:none';
  document.body.appendChild(fim);
  window.__ease=x=>x<=0?0:x>=1?1:1-Math.pow(1-x,3);
  window.__back=x=>{ if(x<=0) return 0; if(x>=1) return 1; const c1=2.2,c3=c1+1; return 1+c3*Math.pow(x-1,3)+c1*Math.pow(x-1,2); };
}'''
FRAME = r'''([t,T0,PASSO,N])=>{
  const E=window.__ease, B=window.__back;
  const sec=document.querySelector('.sec-tecnica'), tr=sec.querySelector('.tc-trilho'), cards=[...tr.children];
  // título palavra por palavra
  sec.querySelectorAll('h2 .lw').forEach((s,i)=>{ const p=B((t-0.15-i*0.12)/0.45); s.style.transform='translateY('+((1-p)*40)+'px)'; s.style.opacity=Math.min(1,p*1.4); });
  // trilho sobe
  const pu=E((t-0.6)/0.7); tr.style.transform='translateY('+((1-pu)*360)+'px)';
  // posição do carrossel
  let pos=0;
  for(let i=1;i<N;i++){ const tc=T0+PASSO*i; pos+=E((t-(tc-0.55))/0.55); }
  const c0=cards[0], passo=cards[1].offsetLeft-cards[0].offsetLeft;
  tr.scrollLeft=c0.offsetLeft-(tr.clientWidth-c0.clientWidth)/2+pos*passo;
  // escala dos cartões (mesma regra da página)
  const r=tr.getBoundingClientRect(), meio=r.left+r.width/2;
  cards.forEach(c=>{ const b=c.getBoundingClientRect(), d=Math.min(1,Math.abs(b.left+b.width/2-meio)/(b.width*.9));
    c.style.transform='scale('+(1.04-0.12*d)+')'; c.style.opacity=(1-0.35*d); });
  // ✕ e ✓ entram em cada cartão
  cards.forEach((c,i)=>{ const tc=T0+PASSO*i, ms=c.querySelectorAll('.tc-marca');
    ms[0].style.transform='scale('+B((t-tc-0.15)/0.35)+')'; ms[1].style.transform='scale('+B((t-tc-0.65)/0.35)+')'; });
  // fechamento
  const pf=E((t-13.4)/0.5); sec.style.opacity=1-pf; sec.style.transform='translateY('+(-40*pf)+'px)';
  const fim=document.getElementById('fim'), pl=B((t-13.7)/0.55); fim.style.opacity=Math.min(1,(t-13.6)/0.3); fim.style.transform='scale('+(0.8+0.2*pl)+')';
  // bonecos: tempo das animações
  document.querySelectorAll('svg').forEach(s=>{ try{ if(!s.ownerSVGElement){ s.pauseAnimations(); s.setCurrentTime(t); } }catch(e){} });
  document.getAnimations().forEach(a=>{ a.pause(); a.currentTime=t*1000; });
}'''
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 360, 'height': 450}, device_scale_factor=3)
    pg.goto('file:///home/claude/corrersemdoer/_tec.html'); pg.wait_for_timeout(900)
    pg.evaluate(SETUP); pg.wait_for_timeout(300); pg.evaluate('scrollTo(0,0)')
    for k in range(int(DUR * FPS)):
        pg.evaluate(FRAME, [k / FPS, T0, PASSO, N])
        pg.screenshot(path=f'{OUT}{k:04d}.jpg', type='jpeg', quality=92)
    b.close()
pathlib.Path('/home/claude/corrersemdoer/_tec.html').unlink()
print('ok')
