import json, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
UP='/mnt/user-data/uploads/'

BOX=json.load(open('boxes.json'))
OS='/usr/share/fonts/truetype/google-fonts/ofl/opensans/OpenSans[wdth,wght].ttf'
CR='/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/CrimsonText-Italic.ttf'
POP='/usr/share/fonts/truetype/google-fonts/ofl/poppins/Poppins-ExtraBold.ttf'
import os
if not os.path.exists(POP):
    import glob; c=glob.glob('/usr/share/fonts/**/Poppins-*Bold*.ttf',recursive=True); POP=c[0] if c else OS
def fnt(path,size,w=None):
    f=ImageFont.truetype(path,size)
    if w:
        try: f.set_variation_by_axes([w,100])
        except Exception: pass
    return f
from tela2 import tela
def sombra(im,off=(18,22),blur=22,op=110):
    sh=Image.new('RGBA',(im.width+120,im.height+120),(0,0,0,0))
    alpha=im.split()[3].point(lambda v:v*op//255)
    blk=Image.new('RGBA',im.size,(20,30,80,255)); blk.putalpha(alpha)
    sh.paste(blk,(60+off[0],60+off[1]),blk); sh=sh.filter(ImageFilter.GaussianBlur(blur))
    sh.paste(im,(60,60),im); return sh
def arred(im,r):
    m=Image.new('L',im.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,im.width-1,im.height-1),r,fill=255)
    out=im.copy(); out.putalpha(m); return out
def recorte(shot,box,card=True):
    x,y,w,h=[v*3 for v in box]
    if card:
        im=Image.open(shot).convert('RGBA').crop((int(x),int(y),int(x+w+15),int(y+h+15)))
        return arred(im,60)
    pad=40; im=Image.open(shot).convert('RGBA').crop((int(x-pad),int(y-pad),int(x+w+pad),int(y+h+pad)))
    W,H=im.width+36,im.height+36
    st=Image.new('RGBA',(W+24,H+24),(0,0,0,0)); d=ImageDraw.Draw(st)
    d.rounded_rectangle((24,24,W+23,H+23),64,fill=(37,71,181,255))
    d.rounded_rectangle((0,0,W-1,H-1),64,fill=(37,71,181,255))
    inner=arred(im,48); st.alpha_composite(inner,(18,18)); return st
def legenda(fr,txt,y=1560):
    d=ImageDraw.Draw(fr); linhas=txt.split(' / ')
    for i,l in enumerate(linhas):
        partes=[]; 
        for k,seg in enumerate(l.split('*')):
            if seg: partes.append((seg,k%2==1))
        fs=[fnt(CR,84) if it else fnt(OS,66,700) for _,it in partes]
        larg=sum(d.textlength(t,font=f) for (t,_),f in zip(partes,fs)); x=540-larg/2; yy=y+i*92
        for (t,it),f in zip(partes,fs):
            for dx,dy in [(0,4),(2,4),(-2,4)]: d.text((x+dx,yy+dy+(-6 if it else 0)),t,font=f,fill=(10,20,60,140))
            d.text((x,yy+(-6 if it else 0)),t,font=f,fill=(255,255,255)); x+=d.textlength(t,font=f)
def quadro(bg, foto, shot, escala=0.72, rot=0, cx=540, cy=960, foco=None, zoom=1.0, texto_fundo=None, cor_txt=(251,248,240), legend=None, extras=None):
    fr=Image.new('RGBA',(1080,1920),bg)
    ph,M=tela(foto,shot)
    alvo=int(1920*escala*zoom); k=alvo/ph.height
    phs=ph.resize((int(ph.width*k),alvo),Image.LANCZOS)
    if foco:
        sel,idx=foco; bx=BOX[shot.split('.')[0]][sel][idx]
        p=np.array([(bx[0]+bx[2]/2)*3,(bx[1]+bx[3]/2)*3,1.0]); p=M@p; p=p[:2]/p[2]
        ox,oy=p[0]*k,p[1]*k
    else:
        ox,oy=phs.width/2,phs.height/2
    phs=sombra(phs,blur=int(22*zoom),off=(int(18*zoom),int(22*zoom)))
    fr.alpha_composite(phs,(int(cx-ox-60),int(cy-oy-60)))
    if extras: extras(fr)
    return fr
LA=(226,74,21,255); AZ=(47,107,234,255); AM=(246,221,43,255); CRM=(251,248,240,255); VD=(207,239,217,255); AZE=(37,71,181,255)
def ondas(fr,x,y,cor=(255,255,255,255)):
    d=ImageDraw.Draw(fr)
    for i,r in enumerate([40,75,110]): d.arc((x-r,y-r,x+r,y+r),-50,50,fill=cor,width=12)
def bolinhas(fr):
    d=ImageDraw.Draw(fr)
    for i,(c,x,y) in enumerate([((34,179,94),190,560),((246,221,43),890,700),((238,59,46),170,1150)]):
        d.ellipse((x-62+10,y-62+12,x+62+10,y+62+12),fill=(37,71,181,255)); d.ellipse((x-62,y-62,x+62,y+62),fill=c,outline=(37,71,181),width=10)
cenas=[
 ("0–6 s","Joelho: Corre! Leve, no ritmo de conversa. Se tá difícil terminar a frase, vai mais devagar.","Logo pequena no topo; foto 7 entra em speed ramp e balança. Cronômetro correndo na tela.",
   lambda: comlogo(quadro(LA,7,'corre.png',escala=0.62,cy=1075))),
 ("6–10 s","Esse é o Joelho. No app Correr Sem Doer,","Chicote para a foto 5; tela de boas-vindas com o Joelho acenando.",
   lambda: quadro(AZE,5,'joelho_ob.png')),
 ("10–15 s","ele vai no seu ouvido, avisando a hora de correr e a hora de caminhar.","Foto 10; a tela vira de laranja para azul (de Corre para Caminha) e o fundo acompanha.",
   lambda: quadro(AZ,10,'caminha.png')),
 ("15–19 s","E a sua música continua tocando.","Foto 7 balançando no ritmo da música; tela inicial.",
   lambda: quadro(LA,7,'home2.png')),
 ("19–27 s","Nunca correu? São catorze semanas de treino pra chegar aos seus primeiros cinco quilômetros, começando com corrida e caminhada.","Foto 10; a estrada da Jornada rola dentro da tela e os marcos acendem.",
   lambda: quadro((28,120,72,255),10,'jornada.png')),
 ("27–34 s","Sentiu algum incômodo? Você conta pro app, e ele ajusta o próximo treino.","Foto 5 aproxima; círculo de toque em \"Doeu\".",
   lambda: quadro(AZE,5,'check.png',zoom=1.25)),
 ("34–41 s","E dez minutos de fortalecimento em casa, pra joelho, canela e tornozelo.","Foto 7 aproxima; a lista de exercícios rola.",
   lambda: quadro(AZ,7,'forca.png',zoom=1.25)),
 ("41–46 s","Terminou o treino? Olha até onde você chegou.","Foto 10 com giro rápido e pouso freando; o anel enche e os números contam.",
   lambda: quadro(LA,10,'evo.png',zoom=1.25)),
 ("46–52 s","Joelho: Pode postar. Primeiro treino também merece story.","Foto 5; o leque de Stories abre dentro da tela.",
   lambda: quadro(AZ,5,'res.png')),
 ("52–60 s","Correr Sem Doer. Do zero aos 5K. Abre direto no iPhone ou no Android.","Foto 7 no centro, câmera recuando; logo oficial pequena acima, com o balão balançando.",
   lambda: final()),
]
def comlogo(fr,larg=300,y=110):
    lg=Image.open('logo_oficial.png'); lg=lg.resize((larg,int(lg.height*larg/lg.width)),Image.LANCZOS)
    fr.alpha_composite(lg,(540-larg//2,y)); return fr
def final():
    return comlogo(quadro(LA,7,'home.png',escala=0.62,cy=1075))
frames=[]
for i,(t,narr,mot,fn) in enumerate(cenas):
    fr=fn(); fr.convert('RGB').save(f'quadro_{i+1:02d}.png'); frames.append((t,narr,mot,fr))
import textwrap
def folha(itens,nome,ini):
    tw,th=420,747; pad=30; cap=230; W=3*tw+4*pad; H=len(itens)//3*0+((len(itens)+2)//3)*(th+cap+pad)+pad+90
    sh=Image.new('RGB',(W,H),(245,242,234)); d=ImageDraw.Draw(sh)
    d.text((pad,24),'Storyboard · Correr Sem Doer (60 s)',font=fnt(OS,40,800),fill=(37,71,181))
    for k,(t,narr,mot,fr) in enumerate(itens):
        x=pad+(k%3)*(tw+pad); y=90+(k//3)*(th+cap+pad)
        im=fr.convert('RGB').resize((tw,th),Image.LANCZOS); sh.paste(im,(x,y)); d.rectangle((x,y,x+tw,y+th),outline=(37,71,181),width=3)
        d.text((x,y+th+10),f'{ini+k}. {t}',font=fnt(OS,26,800),fill=(226,74,21))
        yy=y+th+46
        for l in textwrap.wrap('“'+narr+'”',34)[:3]: d.text((x,yy),l,font=fnt(OS,21,600),fill=(37,71,181)); yy+=27
        yy+=4
        for l in textwrap.wrap(mot,40)[:4]: d.text((x,yy),l,font=fnt(OS,18,400),fill=(80,90,120)); yy+=24
    sh.save(nome)
folha(frames[:6],'/home/claude/storyboard-parte-1.png',1)
folha(frames[6:],'/home/claude/storyboard-parte-2.png',7)
print('ok')
