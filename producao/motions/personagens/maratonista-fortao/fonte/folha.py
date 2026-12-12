import sys; sys.path.insert(0,'/home/user/fz'); sys.path.insert(0,'/home/user/mf')
import resvg_py
from lib import *
import base as Bs, fortao as F
FW, FH = 1920, 1290
def g(inner, x, y, s): return f'<g transform="translate({x} {y}) scale({s})">{inner}</g>'
def T(x,y,s,size,w=800,fill=CREME): return f'<text x="{x}" y="{y}" font-family="Sora" font-weight="{w}" font-size="{size}" fill="{fill}" text-anchor="middle" letter-spacing="-1">{s}</text>'
P = Bs.Passada(0, 3, lambda v: dict(k=1, T=0.7, Lland=30, Lpush=44, lift=44, heel=8, vel=300))
T0 = 1.0
fases = [T0, T0 + 0.7/6, T0 + 0.7/3]
def linha(y0, fundo):
    gid = 'gA' if fundo=='A' else 'gL'
    s = f'<clipPath id="c{y0}"><rect x="0" y="{y0}" width="{FW}" height="560"/></clipPath><g clip-path="url(#c{y0})"><rect x="0" y="{y0}" width="{FW}" height="560" fill="url(#{gid})"/>'
    gy = y0 + 500; sc = 1.35
    xs = [230, 600, 930, 1260, 1660]
    s += g(F.frente(), xs[0], gy, sc)
    for i, v in enumerate(fases):
        s += g(F.corre(P, v), xs[1+i], gy, sc)
    s += g(F.brilhos(0,-236,118,7) + F.comemora(), xs[4], gy, sc)
    return s + '</g>'
def defs():
    return (f'<defs><radialGradient id="gA" cx="50%" cy="45%" r="75%"><stop offset="0" stop-color="#2C52C4"/><stop offset=".55" stop-color="#2547B5"/><stop offset="1" stop-color="#1E3C9E"/></radialGradient>'
            f'<radialGradient id="gL" cx="50%" cy="45%" r="75%"><stop offset="0" stop-color="#F0602A"/><stop offset=".55" stop-color="#E24A15"/><stop offset="1" stop-color="#C93D0E"/></radialGradient></defs>')
s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {FW} {FH}" width="{FW}" height="{FH}">' + defs()
s += f'<rect width="{FW}" height="{FH}" fill="#FBF8F0"/>'
s += T(FW/2, 70, 'Maratonista fortão', 48, 800, '#2547B5')
s += T(FW/2, 108, 'de frente · correndo (3 passos do ciclo) · comemorando', 24, 600, '#14296F')
s += linha(130, 'L') + linha(690, 'A')
LB_Y = 1272
for x, lb in zip([230, 600, 930, 1260, 1660], ['parado', 'passo 1', 'passo 2', 'passo 3', 'comemora']):
    s += T(x, LB_Y, lb, 24, 700, '#14296F')
s += '</svg>'
open(sys.argv[1] if len(sys.argv)>1 else '/home/user/fz/folha.png','wb').write(bytes(resvg_py.svg_to_bytes(svg_string=s,font_dirs=['/home/user/fonts'],skip_system_fonts=True)))
