"""Capa do motion Inclinar o corpo: fundo royal, logo, título e a cena do asfalto."""
import sys, resvg_py
sys.path.insert(0, '/home/user/inc/tools')
import render as R
from render import *
v = M['cheirando'] + 0.35
GY, XC, XS = 526, 76, 208
s = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="1080" height="1920">', bg('Z')]
s.append(logo(180, 110, 30, AMARELO_C, CREME, sw=3))
s.append(title(180, 236, [hi_words('Inclina, mas', 'Z'), hi_words('não *deita.*', 'Z')], 34, 99, 0))
s.append(chao(30, 330, GY + 2, 'Z'))
s.append(em(XC, GY, 0.6, corr(v, cara('arc', 'smile', 0.7))))
s.append(em(XS, GY, 0.58, corre(PS2, v, 'feliz', True, T2, AG2)))
nx, ny = cabeca_pos(T2, AG2, 0, 26, 70)
s.append(cheiro(XS + nx * 0.58, GY + ny * 0.58, v, 1.0))
s.append('</svg>')
png = resvg_py.svg_to_bytes(svg_string=''.join(s), font_dirs=['/home/user/fonts'], skip_system_fonts=True, resources_dir='/')
open(sys.argv[1], 'wb').write(bytes(png))
