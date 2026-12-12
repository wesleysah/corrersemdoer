"""Desenhos novos do motion do calor: sol, termômetro, relógio com hora, café, ovo fritando, ondas de calor,
poeira, placa da cidade, roupas (camiseta, boné, protetor, moletom), guarda-sol, cruz e telefone."""
import math
from lib import *

ASF = '#3A3F5C'          # asfalto (faixa pequena, não é fundo)
SOMB = 'rgba(20,41,111,0.16)'


def sol(cx, cy, r, v, cara=None, raios=12, gira=18, op=1.0, fill=AMARELO_C):
    """sol chapado com raios girando. cara: None, 'bravo' ou 'feliz'."""
    a0 = v * gira
    s = ''
    for i in range(raios):
        a = math.radians(a0 + i * 360 / raios)
        r1, r2, wd = r * 1.16, r * 1.48, math.radians(360 / raios * 0.22)
        p = [(cx + r1 * math.cos(a - wd), cy + r1 * math.sin(a - wd)), (cx + r2 * math.cos(a), cy + r2 * math.sin(a)),
             (cx + r1 * math.cos(a + wd), cy + r1 * math.sin(a + wd))]
        d = 'M ' + ' L '.join(f'{x:.2f} {y:.2f}' for x, y in p) + ' Z'
        s += f'<path d="{d}" fill="{fill}" stroke="{NOITE}" stroke-width="3" stroke-linejoin="round"/>'
    s += f'<circle cx="{cx + 4:.2f}" cy="{cy + 5:.2f}" r="{r}" fill="{NOITE}"/>'
    s += f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r}" fill="{fill}" stroke="{NOITE}" stroke-width="3.2"/>'
    k = r / 40
    if cara == 'bravo':
        s += (f'<path d="M {cx - 18 * k:.2f} {cy - 12 * k:.2f} L {cx - 5 * k:.2f} {cy - 6 * k:.2f} M {cx + 18 * k:.2f} {cy - 12 * k:.2f} L {cx + 5 * k:.2f} {cy - 6 * k:.2f}" '
              f'stroke="{NOITE}" stroke-width="{3.4 * k:.2f}" stroke-linecap="round"/>'
              f'<circle cx="{cx - 11 * k:.2f}" cy="{cy - 1 * k:.2f}" r="{3.6 * k:.2f}" fill="{NOITE}"/><circle cx="{cx + 11 * k:.2f}" cy="{cy - 1 * k:.2f}" r="{3.6 * k:.2f}" fill="{NOITE}"/>'
              f'<path d="M {cx - 12 * k:.2f} {cy + 16 * k:.2f} Q {cx:.2f} {cy + 9 * k:.2f} {cx + 12 * k:.2f} {cy + 16 * k:.2f}" stroke="{NOITE}" stroke-width="{3.4 * k:.2f}" fill="none" stroke-linecap="round"/>')
    elif cara == 'feliz':
        s += (f'<path d="M {cx - 16 * k:.2f} {cy - 3 * k:.2f} Q {cx - 11 * k:.2f} {cy - 10 * k:.2f} {cx - 6 * k:.2f} {cy - 3 * k:.2f} M {cx + 6 * k:.2f} {cy - 3 * k:.2f} Q {cx + 11 * k:.2f} {cy - 10 * k:.2f} {cx + 16 * k:.2f} {cy - 3 * k:.2f}" '
              f'stroke="{NOITE}" stroke-width="{3.4 * k:.2f}" fill="none" stroke-linecap="round"/>'
              f'<path d="M {cx - 12 * k:.2f} {cy + 8 * k:.2f} Q {cx:.2f} {cy + 22 * k:.2f} {cx + 12 * k:.2f} {cy + 8 * k:.2f} Z" fill="{NOITE}"/>')
    return f'<g opacity="{op:.3f}">{s}</g>' if op < 1 else s


def ondas(x, y, w_, v, n=3, h=26, op=0.55, cor=None):
    """ondas de calor subindo (linhas onduladas que sobem e somem)."""
    cor = cor or NOITE
    s = ''
    for i in range(n):
        q = (v * 0.7 + i / n) % 1
        yy = y - q * h
        xx = x + (i - (n - 1) / 2) * (w_ / max(n - 1, 1))
        a = 4
        d = f'M {xx:.2f} {yy + 14:.2f} q {a} -3.5 0 -7 q {-a} -3.5 0 -7'
        s += f'<path d="{d}" stroke="{cor}" stroke-width="2.6" fill="none" stroke-linecap="round" opacity="{op * math.sin(math.pi * q):.3f}"/>'
    return s


def poeira(x, y, v, op=1.0, seed=0):
    """nuvenzinhas de poeira atrás do pé."""
    s = ''
    for i in range(4):
        q = (v * 1.6 + i / 4 + seed * 0.13) % 1
        r = 4 + 8 * q
        s += f'<circle cx="{x - 30 * q - i * 3:.2f}" cy="{y - 6 * q - (i % 2) * 4:.2f}" r="{r:.2f}" fill="{CREME}" stroke="{NOITE}" stroke-width="2" opacity="{op * (1 - q) * 0.9:.3f}"/>'
    return s


def placa(cx, gy, label, sc=1.0, sub=None):
    """placa de cidade na estrada (verde de rodovia trocada por creme, pra não brigar com o fundo)."""
    fs = 15
    lw = tw(label, fs, 800, -0.02) + 30
    hh = 34 if not sub else 46
    s = f'<rect x="-3" y="{-118}" width="6" height="118" fill="{NOITE}"/>'
    s += rrect(-lw / 2, -118 - hh, lw, hh, 8, VERDE, NOITE, 3, (3, 4))
    s += f'<rect x="{-lw / 2 + 4:.2f}" y="{-118 - hh + 4:.2f}" width="{lw - 8:.2f}" height="{hh - 8:.2f}" rx="5" fill="none" stroke="{BRANCO}" stroke-width="1.6"/>'
    s += text(0, -118 - hh + 22, label, fs, 800, BRANCO, 'middle', -0.02)
    if sub: s += text(0, -118 - 10, sub, 9, 700, BRANCO, 'middle', 0)
    return grp(s, cx, gy, sc)


def termometro(cx, cy, h, nivel, sc=1.0, label=None):
    """termômetro vertical; nivel 0..1."""
    r = 15
    tube_w = 16
    top = -h
    s = f'<rect x="{-tube_w / 2 + 3}" y="{top + 4}" width="{tube_w}" height="{h}" rx="{tube_w / 2}" fill="{NOITE}"/>'
    s += f'<circle cx="3" cy="{r * 0.4 + 4:.2f}" r="{r}" fill="{NOITE}"/>'
    s += f'<rect x="{-tube_w / 2}" y="{top}" width="{tube_w}" height="{h}" rx="{tube_w / 2}" fill="{BRANCO}" stroke="{NOITE}" stroke-width="3"/>'
    lv = (h - 8) * cl(nivel)
    s += f'<rect x="-4" y="{-lv:.2f}" width="8" height="{lv + 4:.2f}" rx="4" fill="{VERMELHO}"/>'
    s += f'<circle cx="0" cy="{r * 0.4:.2f}" r="{r}" fill="{VERMELHO}" stroke="{NOITE}" stroke-width="3"/>'
    s += f'<rect x="-4" y="-6" width="8" height="12" fill="{VERMELHO}"/>'
    for i in range(1, 5):
        y = top + (h - 8) * i / 5 + 4
        s += f'<path d="M {tube_w / 2 - 6:.2f} {y:.2f} L {tube_w / 2 - 1:.2f} {y:.2f}" stroke="{NOITE}" stroke-width="2" stroke-linecap="round"/>'
    if label:
        s += text(tube_w / 2 + 10, -lv + 5, label, 13, 800, NOITE, 'start', -0.02)
    return grp(s, cx, cy, sc)


def relogio_h(cx, cy, r, hh, mm, fill=BRANCO):
    """relógio de ponteiro marcando hh:mm."""
    s = f'<circle cx="{cx + 3:.2f}" cy="{cy + 4:.2f}" r="{r}" fill="{NOITE}"/>'
    s += f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r}" fill="{fill}" stroke="{NOITE}" stroke-width="3"/>'
    for i in range(12):
        a = 2 * math.pi * i / 12
        rr = 2.2 if i % 3 == 0 else 1.4
        s += f'<circle cx="{cx + (r - 6) * math.sin(a):.2f}" cy="{cy - (r - 6) * math.cos(a):.2f}" r="{rr}" fill="{NOITE}"/>'
    am = 2 * math.pi * mm / 60
    ah = 2 * math.pi * ((hh % 12) + mm / 60) / 12
    s += f'<path d="M {cx:.2f} {cy:.2f} L {cx + (r - 8) * math.sin(am):.2f} {cy - (r - 8) * math.cos(am):.2f}" stroke="{NOITE}" stroke-width="3" stroke-linecap="round"/>'
    s += f'<path d="M {cx:.2f} {cy:.2f} L {cx + (r - 15) * math.sin(ah):.2f} {cy - (r - 15) * math.cos(ah):.2f}" stroke="{NOITE}" stroke-width="4" stroke-linecap="round"/>'
    s += f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="3.2" fill="{VERMELHO}" stroke="{NOITE}" stroke-width="1.6"/>'
    return s


def xicara(cx, cy, sc=1.0, v=0.0, vapor=1.0):
    s = ''
    for i in range(2):
        q = (v * 0.8 + i * 0.5) % 1
        s += (f'<path d="M {-5 + i * 10:.2f} {-20 - q * 14:.2f} q 4 -4 0 -8 q -4 -4 0 -8" stroke="{NOITE}" stroke-width="2.4" fill="none" '
              f'stroke-linecap="round" opacity="{vapor * math.sin(math.pi * q):.3f}"/>')
    s += f'<path d="M 12 -14 q 11 0 11 8 q 0 8 -11 8" fill="none" stroke="{NOITE}" stroke-width="3.4"/>'
    s += f'<path d="M -16 -18 L 16 -18 L 13 6 Q 12 10 8 10 L -8 10 Q -12 10 -13 6 Z" fill="{BRANCO}" stroke="{NOITE}" stroke-width="3" stroke-linejoin="round"/>'
    s += f'<path d="M -14 -18 L 14 -18" stroke="#7A4A2A" stroke-width="3.4"/>'
    return grp(s, cx, cy, sc)


def ovo(cx, cy, sc=1.0, v=0.0, frita=1.0):
    """ovo frito no asfalto, com bolhinhas estourando."""
    wob = 1.2 * math.sin(v * 7)
    d = (f'M -30 {2 + wob:.2f} Q -34 -12 -18 -16 Q -8 -26 8 -18 Q 26 -20 30 -6 Q 36 8 20 12 Q 6 18 -10 12 Q -30 16 -30 {2 + wob:.2f} Z')
    s = f'<path d="{d}" fill="{BRANCO}" stroke="{NOITE}" stroke-width="2.8" stroke-linejoin="round"/>'
    # borda torrada
    s += f'<path d="{d}" fill="none" stroke="#C98B5E" stroke-width="2" opacity="{0.7 * frita:.3f}" transform="scale(0.93)"/>'
    s += f'<circle cx="2" cy="-3" r="10" fill="{AMARELO_C}" stroke="{NOITE}" stroke-width="2.6"/>'
    s += f'<circle cx="-1" cy="-6" r="3" fill="{BRANCO}" opacity="0.8"/>'
    for i in range(6):
        q = (v * 1.9 + i / 6) % 1
        bx = -24 + (i * 37 % 48)
        by = 4 - (i * 13 % 18)
        if abs(bx - 2) < 12 and abs(by + 3) < 12: bx += 16
        s += f'<circle cx="{bx:.2f}" cy="{by:.2f}" r="{1 + 2.4 * q:.2f}" fill="none" stroke="{NOITE}" stroke-width="1.4" opacity="{frita * (1 - q):.3f}"/>'
    return grp(s, cx, cy, sc)


def camiseta(cx, cy, sc=1.0, fill=BRANCO):
    d = 'M -14 -22 L -30 -14 L -36 0 L -24 4 L -22 -4 L -22 24 L 22 24 L 22 -4 L 24 4 L 36 0 L 30 -14 L 14 -22 Q 0 -12 -14 -22 Z'
    s = f'<path d="{d}" fill="{NOITE}" transform="translate(3 4)"/>'
    s += f'<path d="{d}" fill="{fill}" stroke="{NOITE}" stroke-width="3" stroke-linejoin="round"/>'
    return grp(s, cx, cy, sc)


def bone(cx, cy, sc=1.0, fill=None):
    fill = fill or BRANCO
    s = (f'<path d="M -24 6 Q -26 -22 0 -24 Q 26 -22 24 6 Z" fill="{NOITE}" transform="translate(3 4)"/>'
         f'<path d="M 18 4 Q 40 2 46 10 Q 30 14 16 12 Z" fill="{NOITE}" transform="translate(3 4)"/>'
         f'<path d="M -24 6 Q -26 -22 0 -24 Q 26 -22 24 6 Z" fill="{fill}" stroke="{NOITE}" stroke-width="3" stroke-linejoin="round"/>'
         f'<path d="M 18 4 Q 40 2 46 10 Q 30 14 16 12 Z" fill="{fill}" stroke="{NOITE}" stroke-width="3" stroke-linejoin="round"/>'
         f'<path d="M 0 -24 L 0 4" stroke="{NOITE}" stroke-width="2" opacity="0.5"/><circle cx="0" cy="-24" r="3" fill="{NOITE}"/>')
    return grp(s, cx, cy, sc)


def protetor(cx, cy, sc=1.0):
    s = (f'<rect x="-13" y="-22" width="26" height="46" rx="8" fill="{NOITE}" transform="translate(3 4)"/>'
         f'<rect x="-13" y="-22" width="26" height="46" rx="8" fill="{BRANCO}" stroke="{NOITE}" stroke-width="3"/>'
         f'<rect x="-8" y="-34" width="16" height="13" rx="3" fill="{LARANJA_V}" stroke="{NOITE}" stroke-width="2.6"/>'
         f'<circle cx="0" cy="0" r="7" fill="{AMARELO_C}" stroke="{NOITE}" stroke-width="2.2"/>'
         f'<text x="0" y="17" font-family="Sora" font-weight="800" font-size="7.5" fill="{NOITE}" text-anchor="middle">FPS</text>')
    return grp(s, cx, cy, sc)


def guarda_sol(cx, cy, sc=1.0):
    s = (f'<path d="M 0 -26 L 0 34 Q 0 40 -6 40" stroke="{NOITE}" stroke-width="3.4" fill="none" stroke-linecap="round"/>'
         f'<path d="M -40 -6 Q -38 -40 0 -42 Q 38 -40 40 -6 Q 30 -14 20 -6 Q 10 -14 0 -6 Q -10 -14 -20 -6 Q -30 -14 -40 -6 Z" fill="{NOITE}" transform="translate(3 4)"/>'
         f'<path d="M -40 -6 Q -38 -40 0 -42 Q 38 -40 40 -6 Q 30 -14 20 -6 Q 10 -14 0 -6 Q -10 -14 -20 -6 Q -30 -14 -40 -6 Z" fill="{LARANJA_V}" stroke="{NOITE}" stroke-width="3" stroke-linejoin="round"/>'
         f'<path d="M 0 -42 Q -10 -24 -20 -6 M 0 -42 Q 10 -24 20 -6" stroke="{NOITE}" stroke-width="2.2" fill="none"/>'
         f'<ellipse cx="0" cy="44" rx="34" ry="6" fill="{NOITE}" opacity="0.18"/>')
    return grp(s, cx, cy, sc)


def cruz(cx, cy, sc=1.0):
    s = (f'<rect x="-22" y="-22" width="44" height="44" rx="12" fill="{NOITE}" transform="translate(3 4)"/>'
         f'<rect x="-22" y="-22" width="44" height="44" rx="12" fill="{BRANCO}" stroke="{NOITE}" stroke-width="3"/>'
         f'<path d="M -6 -14 L 6 -14 L 6 -6 L 14 -6 L 14 6 L 6 6 L 6 14 L -6 14 L -6 6 L -14 6 L -14 -6 L -6 -6 Z" fill="{VERMELHO}" stroke="{NOITE}" stroke-width="2.2" stroke-linejoin="round"/>')
    return grp(s, cx, cy, sc)


def telefone(cx, cy, sc=1.0, cor=BRANCO):
    d = ('M -10 -12 Q -14 -10 -13 -4 Q -10 8 2 14 Q 8 16 11 12 L 13 9 Q 14 7 12 6 L 6 2 Q 4 1 2 3 L 0 5 '
         'Q -5 2 -7 -3 L -5 -5 Q -3 -7 -4 -9 L -8 -14 Q -9 -15 -10 -12 Z')
    return grp(f'<path d="{d}" fill="{cor}" stroke="{NOITE}" stroke-width="2.4" stroke-linejoin="round"/>', cx, cy, sc)


def moletom(gordo=True):
    """capuz do moletom preto do Sonhador (por cima, nas costas e na cabeça) e cordinhas."""
    G = 14 if gordo else 0
    return (f'<path d="M -46 -196 Q -66 -228 -48 -258 L -40 -244 Q -50 -222 -36 -200 Z" fill="#232A4A" stroke="#14296F" stroke-width="4" stroke-linejoin="round"/>'
            f'<path d="M -6 -196 L -9 -170 M 8 -196 L 11 -170" stroke="{BRANCO}" stroke-width="2.6" stroke-linecap="round"/>'
            f'<circle cx="-9" cy="-168" r="2.6" fill="{BRANCO}"/><circle cx="11" cy="-168" r="2.6" fill="{BRANCO}"/>')


def etiqueta_prom(cx, cy, sc=1.0, rot=8):
    s = (f'<path d="M -30 -12 L 22 -12 L 34 0 L 22 12 L -30 12 Z" fill="{NOITE}" transform="translate(3 4)"/>'
         f'<path d="M -30 -12 L 22 -12 L 34 0 L 22 12 L -30 12 Z" fill="{VERMELHO}" stroke="{NOITE}" stroke-width="2.6" stroke-linejoin="round"/>'
         f'<circle cx="24" cy="0" r="2.8" fill="{CREME}" stroke="{NOITE}" stroke-width="1.6"/>'
         f'<text x="-4" y="4" font-family="Sora" font-weight="800" font-size="11" fill="{BRANCO}" text-anchor="middle" letter-spacing="-0.3">-70%</text>')
    return grp(s, cx, cy, sc, rot=rot)


def nascer(cx, cy, sc=1.0, v=0.0, por=False):
    """ícone de sol no horizonte (nascer ou pôr do sol) dentro de um cartãozinho."""
    s = rrect(-40, -34, 80, 68, 16, BRANCO, NOITE, 3, (3, 4))
    s += '<clipPath id="nh{0}"><rect x="-40" y="-34" width="80" height="68" rx="16"/></clipPath>'.format('p' if por else 'n')
    inner = f'<rect x="-40" y="-34" width="80" height="68" fill="{"#FFD7B8" if por else "#FFF3C4"}"/>'
    up = 2 * math.sin(v * 1.6)
    inner += sol(0, 10 + up, 15, v, None, 10, 10, 1.0, LARANJA_V if por else AMARELO_C)
    inner += f'<rect x="-40" y="12" width="80" height="24" fill="{LARANJA if por else "#F6C431"}" stroke="{NOITE}" stroke-width="2.6"/>'
    s += f'<g clip-path="url(#nh{"p" if por else "n"})">{inner}</g>'
    s += f'<rect x="-40" y="-34" width="80" height="68" rx="16" fill="none" stroke="{NOITE}" stroke-width="3"/>'
    return grp(s, cx, cy, sc)
