"""Capa do motion 'Correr no calor': laranja, Lampião correndo dentro do sol, pergunta no topo."""
import sys; sys.path.insert(0, '/home/user/calor/tools')
import resvg_py, render_calor as R
import props_calor as PC
import lampiao as L
import base as Bs
from lib import *

v = 9.0
head = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="1080" height="1920">' + R.bg('L')
s = R.logo(180, 56, 22, AMARELO_C, CREME, sw=2)
s += words_line(180, 176, [('Correr', CREME), ('no', CREME)], 42)
s += words_line(180, 222, [('calor?', AMARELO_C)], 42)
cx, cy = 180, 400
s += PC.sol(cx, cy, 104, v, None, 14, 14)
gy, sc = 494, 0.52
s += Bs.chao_corre(92, 268, gy, R.PAS2.dist(v) * sc, 1.0, NOITE, 26)
s += PC.ondas(180, gy - 8, 150, v, 4, 30, 0.5)
s += R.grp(L.corre(R.PAS2, v, 'cansado', 1.0, -14), 180, gy, sc)
s += R.gotas_cabeca(180, gy - 0.5 * 236, sc, v, 1.0)
s += Bs.tag(180, 572, 'Até Lampião correu do sol', 1.0, AMARELO_C, 16, NOITE)
s = head + s + '</svg>'
open(sys.argv[1], 'wb').write(bytes(resvg_py.svg_to_bytes(svg_string=s, font_dirs=['/home/user/fonts'], skip_system_fonts=True, resources_dir='/')))
