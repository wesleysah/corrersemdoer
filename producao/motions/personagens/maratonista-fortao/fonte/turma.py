import sys; sys.path.insert(0,'/home/user/fz'); sys.path.insert(0,'/home/user/mf')
import resvg_py
from lib import *
import fortao as F
FW, FH = 1440, 1000
def T(x,y,s,size,w=800,fill='#14296F'): return f'<text x="{x}" y="{y}" font-family="Sora" font-weight="{w}" font-size="{size}" fill="{fill}" text-anchor="middle" letter-spacing="-1">{s}</text>'
s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {FW} {FH}" width="{FW}" height="{FH}"><rect width="{FW}" height="{FH}" fill="#FBF8F0"/>'
s += T(FW/2, 60, 'Fortão ao lado da turma', 40)
for row,(fill,y0) in enumerate([('#E24A15',90),('#2547B5',530)]):
    s += f'<rect x="0" y="{y0}" width="{FW}" height="420" fill="{fill}"/>'
    xs=[220,540,860,1220]
    # artes do app: viewBox 260x330, chão em y 320
    for x,k in zip(xs[:3],['anda','amarelo','verde']):
        s += f'<svg x="{x-130*1.2}" y="{y0+400-320*1.2}" width="{260*1.2}" height="{330*1.2}" viewBox="0 0 260 330" overflow="visible">{__import__("smil").inner(ART[k],1.0)[1]}</svg>'
    s += f'<g transform="translate({xs[3]} {y0+400}) scale(1.2)">{F.frente()}</g>'
for x,lb in zip([220,540,860,1220],['sabichão','cheinho','maratonista','fortão (novo)']):
    s += T(x, 985, lb, 26, 700)
s += '</svg>'
open('/home/user/fz/turma.png','wb').write(bytes(resvg_py.svg_to_bytes(svg_string=s,font_dirs=['/home/user/fonts'],skip_system_fonts=True)))
