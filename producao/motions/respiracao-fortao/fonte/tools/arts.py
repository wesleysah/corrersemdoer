import sys; sys.path.insert(0,'/home/user/resp/tools')
import resvg_py
from lib import *
import base as Bs
keys=['verde','amarelo','festa','corre','anda','joelho','joelhoPlaca','joelhoFrame','forca']
s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="1080" height="1920">'+DEFS+bg('A')
for i,k in enumerate(keys):
    x=10+(i%3)*118; y=40+(i//3)*200
    s+=art(k,x,y,104,150,1.0)+text(x+52,y+172,k,12,700,CREME)
P=Bs.Passada(0,3,lambda v:dict(k=1,T=0.7,Lland=30,Lpush=44,lift=44,heel=8,vel=300))
s+=Bs.corredor(P,1.0,70,630,0.3)+Bs.corredor(P,1.2,180,630,0.3,gordo=True)+Bs.corredor(P,1.4,290,630,0.3,camisa=VERDE)
s+='</svg>'
open('/home/user/cn/out/arts.png','wb').write(bytes(resvg_py.svg_to_bytes(svg_string=s,font_dirs=['/home/user/fonts'],skip_system_fonts=True,resources_dir='/')))
