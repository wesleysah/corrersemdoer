"""Capa do roteiro 7: céu, escada, cheinho de capacete e a pergunta."""
import sys; sys.path.insert(0, '/home/user/r7/tools')
import resvg_py, render as R
from lib import *
from base import tag
v = 3.4
s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="1080" height="1920">' + DEFS + bg('A')
c = R.cena1(R.OFF + v, v)
# só a escada e o cheinho (sem títulos): redesenha título próprio por cima
import re
s += c.split('<text')[0] if False else ''
x, y, pes, trem, _ = R.pos_cheinho(v)
pe = ''
a = f'<rect x="-10" y="{R.ST_Y}" width="{R.ST_X + 10}" height="400" fill="{R.CEU_ESC}"/>'
a += f'<path d="M -10 {R.ST_Y} L {R.ST_X} {R.ST_Y}" stroke="{NOITE}" stroke-width="2.6"/>'
import canela as C
a += C.escada(R.ST_X, R.ST_Y, R.ST_N, R.ST_W, R.ST_H, R.CEU_ESC, 400)
fy = R.ST_Y + R.ST_N * R.ST_H
a += f'<rect x="{R.ST_X + R.ST_N * R.ST_W}" y="{fy}" width="200" height="400" fill="{R.CEU_ESC}"/><path d="M {R.ST_X + R.ST_N * R.ST_W} {fy} L 372 {fy}" stroke="{NOITE}" stroke-width="2.6"/>'
s += '<g transform="translate(0 -64)">' + a
s += R.cheinho2(v, x, y, R.CH1_SC, 'dor', 0.16, 0.55, R.capacete(1.0, v), pes, 0.0)
s += tag(x + 62, y - 150, 'ai!', 1.0, BRANCO, 13, LARANJA) + '</g>'
s += words_line(180, 112, [('Dia', NOITE), ('seguinte', NOITE)], 32)
s += words_line(180, 150, [('ao', NOITE), ('treino:', LARANJA)], 32)
s += tag(180, 194, 'normal ou alerta?', 1.0, BRANCO, 17, AZUL)
s += '</svg>'
open(sys.argv[1], 'wb').write(bytes(resvg_py.svg_to_bytes(svg_string=s, font_dirs=['/home/user/fonts'], skip_system_fonts=True, resources_dir='/')))
