"""Ilustrações dos guias extras (tênis, comida e playlist) no estilo do app.

Gera o objeto ILU (SVG estático, sem animação) e grava a linha `const ILU = {...};`
em app/index.html, logo antes de `const GUIAS`. Rodar de novo depois de mudar um desenho:

    python3 producao/tools/guias_ilu.py            # atualiza o app
    python3 producao/tools/guias_ilu.py --png DIR  # também salva um PNG de cada desenho (precisa de cairosvg)

Regras: traço azul #2547B5 de 4 px com cantos redondos, cores chapadas da paleta do app,
texto em Sora com no mínimo 13 px no viewBox (300 de largura, fica perto de 11,5 px no celular).
"""
import json, os, re, sys

AZ, BR, CR, AM, AMC, LJ, LJE, AZV, VD, VM, CEU, RS, AR = (
    '#2547B5', '#FFFDF8', '#FBF8F0', '#F6DD2B', '#FFE14A', '#FF6B2C', '#E24A15',
    '#2F6BEA', '#22B35E', '#EE3B2E', '#8CCBEF', '#FF8FA3', '#F2E8D5')
TXT = '#34479A'
F = "Sora, Arial, sans-serif"


def svg(w, h, inner, label):
    return (f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{label}" '
            f'style="display:block;width:100%;height:auto">{inner}</svg>')


def t(x, y, s, size=14, w=700, fill=AZ, anchor='middle', ls=0):
    s = s.replace('&', '&amp;')
    return (f'<text x="{x}" y="{y}" font-family="{F}" font-size="{size}" font-weight="{w}" fill="{fill}" '
            f'text-anchor="{anchor}" letter-spacing="{ls}">{s}</text>')


def P(d, fill='none', sw=4, stroke=AZ, extra=''):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'


def C(cx, cy, r, fill=BR, sw=4, stroke=AZ, extra=''):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'


def R(x, y, w, h, rx=8, fill=BR, sw=4, stroke=AZ, extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'


def g(inner, x=0, y=0, sc=1, rot=0):
    tr = f'translate({x} {y})'
    if rot: tr += f' rotate({rot})'
    if sc != 1: tr += f' scale({sc})'
    return f'<g transform="{tr}">{inner}</g>'


def chao(cx, cy, rx, ry=7):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{AZ}" opacity="0.14"/>'


def num(x, y, n, fill=LJ, r=12):
    return C(x, y, r, fill, 3) + t(x, y + 5, str(n), 14, 800, BR)


# ------------------------------------------------------------------ peças
def tenis(upper=BR, faixa=LJ, sola=AZV, meio=CR, gasto=False, reto=False, placa=False, tag=None):
    """tênis de lado, bico para a direita, apoiado em y=0, de x=0 (calcanhar) a x=132 (bico)."""
    s = ''
    if reto:   # sapatênis: sola reta e fina, cano baixo
        s += P('M 0 0 L 132 0 L 132 -10 L 0 -10 Z', sola)
        s += P('M 2 -10 Q 0 -44 16 -50 L 40 -50 Q 58 -40 96 -34 Q 130 -30 130 -10 Z', upper)
        s += P('M 46 -44 L 52 -36 M 58 -42 L 64 -34 M 70 -40 L 76 -32', sw=3)
        return s
    # sola de borracha
    s += P('M 4 0 L 120 0 Q 134 -1 133 -10 L 3 -10 Q -2 -5 4 0 Z', sola)
    if gasto:
        s += P('M 30 0 L 34 -6 L 38 0 M 70 0 L 74 -7 L 78 0 M 100 0 L 103 -5 L 106 0', BR, 3)
    # entressola (amortecimento)
    s += P('M 3 -10 L 133 -10 Q 136 -20 124 -24 L 70 -26 Q 30 -26 6 -30 Q -2 -22 3 -10 Z', meio if not gasto else '#E6DCC6')
    if gasto:
        s += P('M 20 -18 Q 30 -14 40 -19 M 60 -17 Q 72 -21 84 -16', sw=2.6)
    if placa:
        s += P('M 14 -18 Q 60 -15 126 -17', sw=5, stroke='#1A1A2E')
    # cabedal
    s += P('M 6 -30 Q 0 -64 12 -74 Q 24 -80 32 -70 Q 40 -60 56 -58 Q 98 -54 124 -24 L 70 -26 Q 30 -26 6 -30 Z', upper)
    # faixa e cadarço
    s += P('M 26 -34 Q 58 -40 84 -28', sw=5, stroke=faixa)
    s += P('M 48 -58 L 54 -50 M 60 -56 L 66 -48 M 72 -53 L 78 -45', sw=3)
    if gasto:
        s += P('M 20 -60 Q 24 -56 22 -50', sw=2.6)
    if tag:
        s += P('M 10 -60 Q -6 -64 -14 -56', sw=2.6)
        s += g(P('M 0 0 L 10 -12 L 58 -12 L 58 12 L 10 12 Z', AMC, 3.4) + C(12, 0, 3.4, AZ, 0) +
               t(35, 5, tag, 13, 800, AZ), -14, -56, 1, 160)
    return s


def pe():
    """pegada (sola do pé) de cima, centro em 0,0, dedos para cima."""
    return (P('M -10 18 Q -14 0 -9 -12 Q -4 -22 4 -20 Q 12 -16 11 -2 Q 10 10 8 20 Q 2 28 -4 26 Q -10 24 -10 18 Z', AZ, 0) +
            C(-8, -28, 3.6, AZ, 0) + C(-1, -31, 3.4, AZ, 0) + C(6, -30, 3.2, AZ, 0) + C(11, -26, 2.8, AZ, 0))


def x_vermelho(cx, cy, r=12):
    return C(cx, cy, r, VM, 3) + P(f'M {cx-5} {cy-5} L {cx+5} {cy+5} M {cx+5} {cy-5} L {cx-5} {cy+5}', sw=3.4, stroke=BR)


def ok_verde(cx, cy, r=12):
    return C(cx, cy, r, VD, 3) + P(f'M {cx-5} {cy} L {cx-1} {cy+4} L {cx+6} {cy-4}', sw=3.4, stroke=BR)


def nota(cx, cy, sc=1, fill=AZ):
    return g(C(0, 0, 6, fill, 0, extra='transform="rotate(-20)"') + P('M 5 -2 L 5 -26 Q 12 -22 16 -14', sw=3.4, stroke=fill), cx, cy, sc)


# ------------------------------------------------------------------ TÊNIS
def t_anatomia():
    s = chao(150, 150, 120, 8)
    s += g(tenis() + P('M 14 -32 Q 8 -60 20 -64 Q 32 -66 38 -56 Q 62 -50 92 -42 Q 106 -38 108 -31 Z', '#F2BE96', 2.6,
                     extra='stroke-dasharray="5 5" fill-opacity=".75"'), 62, 148, 1.32)
    # um dedo de espaço entre o dedão e a ponta
    s += P('M 206 106 L 222 106', sw=3, stroke=LJE) + P('M 206 100 L 206 112 M 222 100 L 222 112', sw=3, stroke=LJE)
    # chamadas
    s += P('M 138 70 L 128 50', sw=3) + num(124, 40, 1)
    s += P('M 216 100 L 244 74', sw=3) + num(250, 64, 2)
    s += P('M 76 92 L 50 70', sw=3) + num(42, 62, 3)
    s += P('M 150 128 L 160 100', sw=3, extra='opacity="0"')
    s += P('M 120 124 L 104 104', sw=3, extra='opacity="0"')
    s += P('M 170 130 L 196 172', sw=3) + num(202, 180, 4)
    s += t(150, 22, 'coração do pé: conforto', 13, 600, TXT, ls=0) if False else ''
    return svg(300, 196, s, 'Tênis de lado com quatro pontos marcados: conforto, um dedo de espaço na ponta, calcanhar firme e amortecimento médio')


def ic_placa():
    s = chao(36, 58, 30, 5) + g(tenis(placa=True), 4, 56, 0.48)
    s += P('M 58 8 L 50 22 L 58 22 L 50 36', AMC, 3)
    return svg(72, 66, s, 'Tênis com placa de carbono')


def ic_lancamento():
    s = chao(36, 58, 30, 5) + g(tenis(upper=AMC, faixa=AZV), 4, 56, 0.48)
    pts = []
    import math
    for i in range(16):
        r = 15 if i % 2 == 0 else 10
        a = math.pi * 2 * i / 16
        pts.append(f'{54 + r * math.cos(a):.1f} {20 + r * math.sin(a):.1f}')
    s += P('M ' + ' L '.join(pts) + ' Z', VM, 3) + t(54, 24.5, 'NOVO', 7.5, 800, BR)
    return svg(72, 66, s, 'Tênis de lançamento com selo de novo')


def ic_pisada():
    s = R(12, 6, 48, 54, 10, CEU, 3)
    s += g(pe(), 36, 38, 0.8)
    s += P('M 16 26 L 56 26', sw=3, stroke=VM)
    return svg(72, 66, s, 'Pegada passando por um exame de pisada')


def ic_sapatenis():
    s = chao(36, 58, 30, 5) + g(tenis(upper='#C9B79C', sola='#7A6A55', reto=True), 4, 56, 0.48)
    return svg(72, 66, s, 'Sapatênis de sola reta e dura')


def ic_gasto():
    s = chao(36, 58, 30, 5) + g(tenis(gasto=True, upper='#EFE8DA', faixa='#C98A6A', sola='#7C95C9'), 4, 56, 0.48)
    return svg(72, 66, s, 'Tênis velho com a sola gasta')


def ic_apertado():
    s = chao(36, 58, 30, 5) + g(tenis(), 10, 56, 0.4)
    s += P('M 2 38 L 10 38 M 6 32 L 10 38 L 6 44', sw=3, stroke=VM)
    s += P('M 70 38 L 62 38 M 66 32 L 62 38 L 66 44', sw=3, stroke=VM)
    s += R(20, 4, 32, 18, 6, AMC, 3) + t(36, 17.5, '-½', 12, 800, AZ)
    return svg(72, 66, s, 'Tênis meio número menor, apertando o pé')


def t_gastar():
    s = chao(78, 150, 62, 7) + chao(224, 150, 62, 7)
    s += g(tenis(), 18, 148, 0.92)
    s += g(tenis(upper=AMC, faixa=AZV), 164, 148, 0.92)
    # etiquetas
    s += P('M 50 86 Q 46 74 54 66', sw=3)
    s += g(P('M 0 0 L 12 -15 L 84 -15 L 84 15 L 12 15 Z', AMC, 3.4) + C(14, 0, 3.6, AZ, 0) + t(50, 5.5, 'R$ 899', 15, 800, AZ), 34, 50, 1, -12)
    s += P('M 196 86 Q 192 74 200 66', sw=3)
    s += g(P('M 0 0 L 12 -15 L 60 -15 L 60 15 L 12 15 Z', VD, 3.4) + C(14, 0, 3.6, AZ, 0) + t(38, 5.5, '$', 16, 800, BR), 182, 52, 1, -12)
    s += t(150, 114, '=', 30, 800, AZ)
    s += t(78, 182, 'Vitrine', 14, 800, AZ) + t(224, 182, 'Linha de entrada', 14, 800, AZ)
    return svg(300, 192, s, 'Dois tênis parecidos: o de vitrine com etiqueta de R$ 899 e o da linha de entrada, mais barato')


def t_trocar():
    s = ''
    x0, x1, y = 24, 276, 92
    s += R(x0, y - 10, x1 - x0, 20, 10, BR, 3.4)
    # faixa de troca 500 a 800 km (escala até 900)
    xa, xb = x0 + (x1 - x0) * 500 / 900, x0 + (x1 - x0) * 800 / 900
    s += R(xa, y - 10, xb - xa, 20, 0, LJ, 0) + R(x0, y - 10, x1 - x0, 20, 10, 'none', 3.4)
    for km, lab in ((0, '0'), (500, '500'), (800, '800 km')):
        x = x0 + (x1 - x0) * km / 900
        s += P(f'M {x} {y + 12} L {x} {y + 20}', sw=3) + t(x + (8 if km == 0 else 0), y + 38, lab, 13, 700, TXT)
    s += g(tenis(), 18, 68, 0.42) + t(46, 22, 'novo', 13, 700, TXT)
    s += g(tenis(gasto=True, upper='#EFE8DA', faixa='#C98A6A', sola='#7C95C9'), 196, 68, 0.42) + t(224, 22, 'hora de trocar', 13, 700, TXT)
    s += P(f'M 88 50 Q 140 36 184 50', sw=3, extra='stroke-dasharray="3 7"') + P('M 176 42 L 186 50 L 176 56', sw=3)
    return svg(300, 140, s, 'Régua de quilômetros: o tênis novo no zero e a faixa de troca entre 500 e 800 km')


# ------------------------------------------------------------------ COMIDA
def banana(sc=1):
    s = P('M -26 -8 Q -2 28 26 -8 Q 0 12 -26 -8 Z', AMC, 3.4)
    s += P('M 26 -8 L 31 -15', sw=4.4, stroke='#7A5A2A') + P('M -26 -8 L -28 -10', sw=4.4, stroke='#7A5A2A')
    return g(s, 0, 0, sc)


def prato(sc=1, cheio=True):
    s = f'<ellipse cx="0" cy="0" rx="30" ry="12" fill="{BR}" stroke="{AZ}" stroke-width="3.4"/>'
    if cheio:
        s += P('M -18 -4 Q -14 -18 -2 -12 Q 4 -22 14 -12 Q 22 -14 20 -4 Z', '#9BD46A', 3)
        s += C(-6, -6, 5, VM, 2.6) + C(8, -6, 5, '#B5752E', 2.6)
    return g(s, 0, 0, sc)


def ovo():
    return f'<ellipse cx="0" cy="0" rx="13" ry="16" fill="{BR}" stroke="{AZ}" stroke-width="3.4"/>' + C(0, 3, 6, AMC, 2.6)


def coxa():
    return g(P('M -6 6 Q -18 -10 -2 -16 Q 16 -20 12 -2 Q 8 8 -6 6 Z', '#D98A4E', 3.4) +
             P('M -4 4 L 10 16', sw=6) + P('M -4 4 L 10 16', sw=2.4, stroke=BR) + C(12, 18, 3.6, BR, 2.6), 0, -2)


def feijao():
    return (f'<ellipse cx="0" cy="6" rx="18" ry="8" fill="{BR}" stroke="{AZ}" stroke-width="3.4"/>' +
            P('M -16 4 Q 0 -10 16 4', '#7A3E22', 3) + C(-5, 0, 2, '#4A2414', 0) + C(4, -1, 2, '#4A2414', 0))


def arroz():
    s = P('M -18 -2 Q -16 16 0 16 Q 16 16 18 -2 Z', CEU, 3.4)
    s += P('M -16 -2 Q -10 -16 0 -12 Q 10 -16 16 -2 Z', BR, 3)
    return s


def pao():
    return P('M -18 8 L -18 -6 Q -20 -16 -8 -16 L 8 -16 Q 20 -16 18 -6 L 18 8 Z', '#E9B66A', 3.4) + P('M -12 -4 L -8 -8 M -2 -4 L 2 -8 M 8 -4 L 12 -8', sw=2.6)


def batata():
    return f'<ellipse cx="0" cy="2" rx="17" ry="12" fill="#D9A766" stroke="{AZ}" stroke-width="3.4"/>' + C(-6, 0, 1.6, AZ, 0) + C(5, 4, 1.6, AZ, 0) + C(4, -4, 1.4, AZ, 0)


def gota(cx, cy, fill, sc=1):
    return g(P('M 0 -16 Q 13 2 10 8 Q 6 16 0 16 Q -6 16 -10 8 Q -13 2 0 -16 Z', fill, 3.2), cx, cy, sc)


def c_antes():
    s = ''
    y = 104
    s += P(f'M 20 {y} L 248 {y}', sw=4) + P(f'M 240 {y-8} L 250 {y} L 240 {y+8}', sw=4)
    # bandeira do treino
    s += P('M 262 112 L 262 58', sw=4) + P('M 262 60 L 288 68 L 262 78 Z', LJ, 3.4)
    s += t(266, 132, 'treino', 14, 800, AZ)
    for x, top, sub in ((68, '2 a 3 h', 'refeição grande'), (170, '30 a 60 min', 'lanche leve')):
        s += P(f'M {x} {y-8} L {x} {y+8}', sw=4)
        s += t(x, 128, top, 14, 800, AZ) + t(x, 146, sub, 13, 600, TXT)
    s += g(prato(), 68, 78, 1.05)
    s += g(banana(), 170, 76, 1.05)
    s += t(150, 24, 'quanto tempo antes de correr', 13, 700, TXT)
    return svg(300, 156, s, 'Linha do tempo até o treino: refeição grande de 2 a 3 horas antes e lanche leve de 30 a 60 minutos antes')


def c_depois():
    s = ''
    s += R(8, 8, 124, 92, 16, '#FFE3D6', 3.4) + R(168, 8, 124, 92, 16, '#FFF3C4', 3.4)
    s += g(ovo(), 38, 46) + g(coxa(), 72, 48) + g(feijao(), 104, 48)
    s += g(arroz(), 198, 46) + g(pao(), 232, 46, 0.9) + g(batata(), 264, 48, 0.95)
    s += t(70, 88, 'Proteína', 14, 800, AZ) + t(230, 88, 'Carboidrato', 14, 800, AZ)
    s += t(150, 62, '+', 30, 800, AZ)
    # xixi clarinho
    s += t(150, 132, 'Beba água até o xixi ficar clarinho', 13, 700, TXT)
    for i, (cx, col, lab) in enumerate(((66, '#FFF7C2', 'clarinho'), (150, '#F7D54A', 'beba mais'), (234, '#D99A12', 'beba já'))):
        s += gota(cx, 162, col)
        s += t(cx, 196, lab, 13, 700 if i == 0 else 600, AZ if i == 0 else TXT)
    s += ok_verde(82, 150, 9)
    return svg(300, 206, s, 'Depois do treino: proteína mais carboidrato, e três cores de xixi, do clarinho ao escuro')


def c_prato():
    cx, cy, r = 150, 82, 60
    s = chao(cx, cy + r + 16, r, 7)
    s += C(cx, cy, r + 10, BR, 4)
    # metade verdura e legume (esquerda), um quarto proteína (direita em cima), um quarto carboidrato (direita embaixo)
    s += P(f'M {cx} {cy - r} A {r} {r} 0 0 0 {cx} {cy + r} Z', '#9BD46A', 3.4)
    s += P(f'M {cx} {cy} L {cx} {cy - r} A {r} {r} 0 0 1 {cx + r} {cy} Z', '#FFB9A8', 3.4)
    s += P(f'M {cx} {cy} L {cx + r} {cy} A {r} {r} 0 0 1 {cx} {cy + r} Z', '#F2D9A2', 3.4)
    for x, y in ((118, 56), (106, 90), (126, 114)):
        s += P(f'M {x} {y + 8} Q {x - 11} {y - 5} {x} {y - 11} Q {x + 11} {y - 5} {x} {y + 8} Z', VD, 2.6) + P(f'M {x} {y + 8} L {x} {y - 5}', sw=2)
    s += C(134, 82, 7, VM, 2.6) + C(108, 120, 5.5, LJ, 2.4)
    s += g(ovo(), 182, 50, 0.72) + P('M 162 70 Q 168 62 182 66 Q 196 72 190 78 Q 178 82 162 70 Z', '#D98A4E', 2.6)
    for x, y in ((166, 98), (176, 106), (188, 96), (162, 112), (180, 118), (194, 108)):
        s += f'<ellipse cx="{x}" cy="{y}" rx="4.2" ry="2.5" fill="{BR}" stroke="{AZ}" stroke-width="1.8"/>'
    s += C(196, 122, 3.8, '#7A3E22', 1.8) + C(186, 128, 3.8, '#7A3E22', 1.8) + C(172, 126, 3.8, '#7A3E22', 1.8)
    for i, (col, forte, resto) in enumerate((('#9BD46A', 'Metade', 'verdura e legume'), ('#FFB9A8', '1/4', 'proteína'),
                                              ('#F2D9A2', '1/4', 'arroz, feijão ou batata'))):
        y = 186 + i * 26
        s += R(52, y - 13, 18, 18, 5, col, 3)
        s += (f'<text x="80" y="{y + 1}" font-family="{F}" font-size="14" fill="{AZ}"><tspan font-weight="800">{forte}</tspan>'
              f'<tspan font-weight="600" fill="{TXT}"> {resto}</tspan></text>')
    return svg(300, 252, s, 'Prato dividido: metade verdura e legume, um quarto proteína e um quarto arroz, feijão ou batata')


def c_emagrecer():
    s = ''
    xs = (36, 106, 176)
    s += C(xs[0], 52, 26, '#FFE3D6', 3.4) + g(prato(0.8), xs[0], 58)
    s += C(xs[1], 52, 26, '#DCE8FF', 3.4) + P(f'M {xs[1]+8} 34 Q {xs[1]-14} 40 {xs[1]-8} 60 Q {xs[1]+2} 74 {xs[1]+18} 62 Q {xs[1]-2} 60 {xs[1]+8} 34 Z', AMC, 3)
    s += t(xs[1] + 16, 40, 'z', 12, 800, AZ) + t(xs[1] + 22, 32, 'z', 10, 800, AZ)
    s += C(xs[2], 52, 26, '#E3F6EA', 3.4) + R(xs[2] - 16, 38, 32, 30, 5, BR, 3) + P(f'M {xs[2]-16} 47 L {xs[2]+16} 47', sw=3)
    s += P(f'M {xs[2]-9} 56 L {xs[2]-6} 59 L {xs[2]-1} 53 M {xs[2]+3} 56 L {xs[2]+6} 59 L {xs[2]+11} 53', sw=2.6, stroke=VD)
    s += t(71, 59, '+', 22, 800, AZ) + t(141, 59, '+', 22, 800, AZ) + t(217, 59, '=', 22, 800, AZ)
    # balança
    s += R(236, 32, 40, 40, 8, BR, 3.4) + P('M 244 46 Q 256 38 268 46', sw=3) + P('M 256 46 L 262 40', sw=3, stroke=VM)
    for x, lab in ((xs[0], 'comida'), (xs[1], 'sono'), (xs[2], 'constância'), (258, 'balança')):
        s += t(x, 104, lab, 13, 700, TXT)
    return svg(300, 114, s, 'Comida, sono e constância juntos mexem na balança')


# ------------------------------------------------------------------ PLAYLIST
def p_batida():
    s = ''
    # pauta com notas em cima e pegadas embaixo, cada batida com um passo
    s += P('M 16 40 L 284 40', sw=3, extra='opacity=".45"')
    xs = [44, 98, 152, 206, 260]
    for i, x in enumerate(xs):
        s += nota(x - 4, 46, 1, AZ)
        s += P(f'M {x} 56 L {x} 92', sw=2.4, extra='stroke-dasharray="2 6" opacity=".6"')
        s += g(pe(), x + (-8 if i % 2 else 8), 114, 0.62, -8 if i % 2 else 8)
    s += t(150, 160, '1 batida da música = 1 passo seu', 14, 800, AZ)
    return svg(300, 170, s, 'Cada batida da música cai junto com um passo')


def p_dobra():
    s = R(10, 10, 280, 84, 16, '#FFF3C4', 3.4)
    s += nota(56, 62, 1.2, AZ)
    s += g(pe(), 110, 52, 0.55, 8) + g(pe(), 136, 58, 0.55, -8)
    s += t(222, 46, '80 BPM', 15, 800, AZ) + t(222, 66, 'com 2 passos', 13, 600, TXT) + t(222, 82, 'por batida = 160', 13, 600, TXT)
    s += t(84, 62, '→', 18, 800, AZ) if False else ''
    return svg(300, 104, s, 'Música de 80 BPM com dois passos por batida vira 160 passos por minuto')


def p_fases():
    base = 160
    dados = ((115, '110 a 120', 'Aquecer', 'e caminhar', CEU), (150, '150', 'Semanas', '1 a 6', LJ),
             (160, '160', 'Semanas', '7 a 11', AMC), (168, '160 a 170', 'Semanas', '12 a 14', VD))
    s = P(f'M 10 {base} L 290 {base}', sw=4)
    w, gap = 58, 12
    for i, (bpm, lab, l1, l2, col) in enumerate(dados):
        x = 20 + i * (w + gap)
        h = 26 + (bpm - 100) * 1.3
        s += P(f'M {x} {base} L {x} {base - h + 10} Q {x} {base - h} {x + 10} {base - h} L {x + w - 10} {base - h} Q {x + w} {base - h} {x + w} {base - h + 10} L {x + w} {base}', col, 3.4)
        s += t(x + w / 2, base - h - 10, lab, 13.5 if len(lab) < 6 else 12.5, 800, AZ)
        s += t(x + w / 2, base + 20, l1, 13, 700, TXT) + t(x + w / 2, base + 36, l2, 13, 700, TXT)
    s += P(f'M 10 {base} L 290 {base}', sw=4)
    s += t(150, 22, 'BPM de cada fase', 13, 700, TXT)
    return svg(300, 206, s, 'Degraus de BPM: 110 a 120 no aquecimento, 150 nas semanas 1 a 6, 160 nas semanas 7 a 11 e 160 a 170 nas semanas 12 a 14')


def p_monte():
    s = R(10, 8, 280, 40, 20, BR, 3.4)
    s += C(34, 28, 8, BR, 3) + P('M 40 34 L 46 40', sw=3.4)
    s += t(58, 33, 'corrida 160 bpm', 14, 700, AZ, 'start')
    capas = (('115', CEU, 'aquecer'), ('150', LJ, 'sem. 1 a 6'), ('160', AMC, 'sem. 7 a 14'))
    for i, (tt, col, sub) in enumerate(capas):
        x = 10 + i * 96
        s += R(x, 66, 88, 88, 14, col, 3.4)
        s += nota(x + 64, 100, 0.9, AZ)
        s += t(x + 10, 144, tt, 18 if len(tt) < 5 else 13, 800, AZ, 'start')
        s += t(x + 44, 176, sub, 12.5, 600, TXT)
    return svg(300, 186, s, 'Busca por corrida 160 bpm e três listas: caminhada, 150 e 160')


ILU = {
    'tn_anat': t_anatomia(), 'tn_placa': ic_placa(), 'tn_lanc': ic_lancamento(), 'tn_pisada': ic_pisada(),
    'tn_sapat': ic_sapatenis(), 'tn_gasto': ic_gasto(), 'tn_apert': ic_apertado(),
    'tn_gastar': t_gastar(), 'tn_trocar': t_trocar(),
    'cm_antes': c_antes(), 'cm_depois': c_depois(), 'cm_prato': c_prato(), 'cm_emag': c_emagrecer(),
    'pl_batida': p_batida(), 'pl_dobra': p_dobra(), 'pl_fases': p_fases(), 'pl_monte': p_monte(),
}

if __name__ == '__main__':
    raiz = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    app = os.path.join(raiz, 'app', 'index.html')
    html = open(app, encoding='utf-8').read()
    linha = 'const ILU = ' + json.dumps(ILU, ensure_ascii=False, separators=(',', ':')) + ';'
    if re.search(r'^const ILU = .*;$', html, re.M):
        html = re.sub(r'^const ILU = .*;$', lambda m: linha, html, count=1, flags=re.M)
    else:
        marca = '/* ---------- Extras: guias'
        assert marca in html
        html = html.replace(marca, '/* Ilustrações dos guias: geradas por producao/tools/guias_ilu.py (não editar à mão). */\n' + linha + '\n' + marca, 1)
    open(app, 'w', encoding='utf-8').write(html)
    print('ILU:', len(ILU), 'desenhos,', len(linha), 'bytes')
    if '--png' in sys.argv:
        import cairosvg
        out = sys.argv[sys.argv.index('--png') + 1]
        os.makedirs(out, exist_ok=True)
        for k, v in ILU.items():
            cairosvg.svg2png(bytestring=v.replace('width:100%;height:auto', '').encode(), write_to=f'{out}/{k}.png', scale=3, background_color=BR)
