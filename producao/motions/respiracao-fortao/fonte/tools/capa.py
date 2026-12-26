"""Capa do motion da respiração: roxo, pergunta no topo e o peito do Fortão com o caminho do ar."""
import sys; sys.path.insert(0, '/home/user/resp/tools')
import resvg_py, render as R
import desenho as D
import fortao as F
from lib import *

v = 16.4
head = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="1080" height="1920">' + R.bg('P')
s = ''
s += words_line(180, 150, [('Correr', CREME), ('só', CREME)], 40)
s += words_line(162, 196, [('pelo', CREME), ('nariz?', AMARELO_C)], 40)
lw = R.linha_larg(['pelo', 'nariz?'], 40)
s += R.selo(162 + lw / 2 + 24, 182, False, 1.0, 16)
inner = ''.join(F.membro([(14 * d, -96), (15 * d, -16)], F.PELE, 27, 19) for d in (-1, 1))
inner += D.busto(0.0, 'fala', 0.4, 1.0, 1.0, None, 0.6, 0.0, 0.0, 1.0, 'cp', 'abertos', 1.0)
inner = grp(inner, R.FX, R.FY)
inner += R.ar_fluxo(R.FX, R.FY, 1.0, v, 1.0, 1.0, 1.0, 1, 1.5, 1.0, 1.0)
inner += R.tag_ft(R.FX, R.FY, 1.0, 76, 320, 'nariz', 1.0, D.bez(*D.C_NARIZ, 0.2))
inner += R.tag_ft(R.FX, R.FY, 1.0, 286, 330, 'boca', 1.0, D.bez(*D.C_BOCA, 0.2))
inner += R.tag_ft(R.FX, R.FY, 1.0, 84, 410, 'traqueia', 1.0, (0, -190))
inner += R.tag_ft(R.FX, R.FY, 1.0, 276, 470, 'pulmões', 1.0, (22, -168))
s += grp(R.cartao(R.PX, R.PY, R.PW, R.PH, inner, 'cp'), 0, 0)
s += R.Bs.tag(180, 548, 'O jeito certo de respirar', 1.0, AMARELO_C, 16, NOITE)
s = head + grp(s, 0, -23) + '</svg>'
open(sys.argv[1], 'wb').write(bytes(resvg_py.svg_to_bytes(svg_string=s, font_dirs=['/home/user/fonts'], skip_system_fonts=True, resources_dir='/')))
