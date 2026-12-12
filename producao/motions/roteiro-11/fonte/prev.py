import sys; sys.path.insert(0,'/home/user/r11/tools')
import resvg_py
from lib import *
import pecas as P
def png(svg, out, w=1080, h=1920):
    b=bytes(resvg_py.svg_to_bytes(svg_string=svg, font_dirs=['/home/user/fonts'], skip_system_fonts=True, resources_dir='/'))
    open(out,'wb').write(b)
if __name__=='__main__':
    s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="1080" height="1920">'+DEFS+bg('A')
    s+=f'<g transform="translate(90 300) scale(0.8)">{P.parado(1.0,"dor",True,1.0,1.0,ofego=1)}</g>'
    s+=f'<g transform="translate(250 300) scale(0.8)">{P.parado(1.0,"sopro",False,0.3,1.0)}</g>'
    s+=P.pontada_fx(130,200,1,1.0)
    s+=P.pastel(80,420,1.0,0.6,1,0.5)+P.relogio(180,420,30,0.6)+P.garrafa(270,420,1.0,0,0.7)
    s+=P.caracol(90,540,1.0)+P.carimbo(220,540,'PROIBIDO!',1)+P.seta_envio(320,540,2)+P.ar(250,170,0.5)
    s+='</svg>'
    png(s,'/home/user/r11/t1.png')
