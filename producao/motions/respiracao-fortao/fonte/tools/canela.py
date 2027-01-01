"""Peças novas do motion da canelite: cheinho pulando num pé segurando a canela, Joelho de muleta, escada,
tênis grande, semana do app, escadinha do treino e a tela 'Quais 3 dias' do app."""
import math
from lib import *
from base import _membro, _tenis, _ik, AZ, AMA, SHORT, CAB
import pecas as P
from props import fones, etiqueta

_cara_orig = P.cara_extra


def _cara(cara):
    if cara == 'choro':
        # olhos fechados tristes, boca aberta pra baixo e lágrimas escorrendo
        return (f'<path d="M -23 -242 Q -15 -236 -8 -242" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
                f'<path d="M 8 -242 Q 15 -236 23 -242" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
                f'<path d="M -13 -210 Q 0 -226 13 -210 Z" fill="{AZ}" stroke="{AZ}" stroke-width="3" stroke-linejoin="round"/>')
    if cara == 'olhando':   # olhando pra baixo, boca reta
        return (f'<circle cx="-13" cy="-234" r="5" fill="{AZ}"/><circle cx="17" cy="-234" r="5" fill="{AZ}"/>'
                f'<path d="M -8 -214 L 10 -214" stroke="{AZ}" stroke-width="4.5" stroke-linecap="round"/>')
    return _cara_orig(cara)


P.cara_extra = _cara


def lagrimas(v, op=1.0):
    """duas cascatas de lágrima saindo dos olhos (coordenadas da cabeça do boneco)."""
    if op <= 0: return ''
    s = ''
    for d in (-1, 1):
        x = d * 16
        s += f'<path d="M {x} -238 Q {x + d * 6} -226 {x + d * 4} -206" stroke="#8CCBEF" stroke-width="7" fill="none" stroke-linecap="round" opacity="{0.9 * op:.3f}"/>'
        for i in range(2):
            q = ((v * 1.8 + i * 0.5 + (0.25 if d > 0 else 0)) % 1)
            yy = -232 + 70 * q
            s += (f'<path d="M {x + d * (8 + 10 * q):.2f} {yy - 7:.2f} q 5 7 0 10 q -5 -3 0 -10 Z" fill="#8CCBEF" stroke="{AZ}" stroke-width="2" '
                  f'opacity="{op * math.sin(math.pi * q):.3f}"/>')
    return s


def cotovelo(sh, hd, l1, l2, lado=1):
    """cotovelo pelo lado escolhido: lado=+1 fica à direita (x maior) da reta ombro-mão."""
    dx, dy = hd[0] - sh[0], hd[1] - sh[1]
    d = max(1e-3, min(math.hypot(dx, dy), l1 + l2 - 0.4))
    base_ = math.atan2(dy, dx)
    a = math.acos(cl((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1))
    c1 = (sh[0] + l1 * math.cos(base_ - a), sh[1] + l1 * math.sin(base_ - a))
    c2 = (sh[0] + l1 * math.cos(base_ + a), sh[1] + l1 * math.sin(base_ + a))
    return max(c1, c2, key=lambda c: c[0] * lado)


def cheinho_canela(v, lev=1.0, curva=1.0, mao=1.0, cara='dor', tremor=0.0, pulo=1.0):
    """cheinho de perfil (para a direita) com a perna da frente levantada e a mão segurando a canela.
    lev: 0 em pé, 1 joelho levantado. curva: tronco inclinado. mao: 0 braço solto, 1 mão na canela.
    pulo: quanto ele fica pulando num pé só."""
    G = 14
    camisa = LARANJA_V
    jit = math.sin(v * 55) * 1.4 * tremor
    hop = -9 * abs(math.sin(v * 7.0)) * pulo * lev
    hy = -110
    s = f'<ellipse cx="4" cy="2" rx="{52 - 10 * (hop / -9):.2f}" ry="8" fill="{AZ}" opacity="0.14"/>'
    g = ''
    # perna de trás (apoio)
    g += _membro([(-8, hy), (-6, -58), (-6, -9)], '#E3A77C')
    g += _tenis(0, -8, 0)
    g += f'<g transform="translate(-14 -4)">{etiqueta(8 + 4 * math.sin(v * 2.3), -1, W=70, H=36, fs=17)}</g>'
    # perna da frente: joelho sobe
    kn = (lerp(12, 54, lev), lerp(-58, -74, lev))
    an = (lerp(14, 50, lev), lerp(-9, -26, lev))
    g += _membro([(10, hy), kn, an], PELE)
    g += _tenis(an[0] + 6, an[1] + 1, lerp(0, -14, lev))
    # ponto da canela (mundo)
    cn = (lerp(kn[0], an[0], 0.5), lerp(kn[1], an[1], 0.5))
    ang = 38 * curva + jit
    ra = math.radians(-ang)
    px, py = cn[0], cn[1] - hy
    cnr = (px * math.cos(ra) - py * math.sin(ra), px * math.sin(ra) + py * math.cos(ra) + hy)
    corpo = ''
    # braço de trás: solto pra trás, se equilibrando
    swing = math.sin(v * 7.0) * 10 * pulo * lev
    sh_b = (-(30 + G) * 0.4, -178)
    el_b = (-44 - G, -148 + swing * 0.3)
    hd_b = (-62 - G, -126 + swing)
    corpo += _membro([sh_b, el_b, hd_b], camisa, 26, 18) + f'<circle cx="{hd_b[0]:.2f}" cy="{hd_b[1]:.2f}" r="10" fill="{PELE}" stroke="{AZ}" stroke-width="4"/>'
    corpo += (f'<path d="M -36 -118 L 36 -118 L 38 -86 L 4 -86 L 0 -96 L -4 -86 L -38 -86 Z" fill="{SHORT}" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>')
    corpo += (f'<path d="M -46 -202 Q -80 -150 -60 -108 Q 4 -90 64 -108 Q 86 -154 46 -202 Q 0 -216 -46 -202 Z" fill="{camisa}" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>'
              f'<path d="M -40 -136 Q 6 -118 50 -136" stroke="#B5502A" stroke-width="3" fill="none" stroke-linecap="round" opacity=".55"/>')
    # braço da frente: do ombro até a canela (IK, cotovelo para fora/frente)
    sh = ((30 + G) * 0.55, -180)
    solta = (40 + G, -104)
    hd = (lerp(solta[0], cnr[0], mao), lerp(solta[1], cnr[1], mao))
    ex, ey = cotovelo(sh, hd, 54, 52, +1)
    corpo += _membro([sh, (ex, ey), hd], camisa, 26, 18) + f'<circle cx="{hd[0]:.2f}" cy="{hd[1]:.2f}" r="10.5" fill="{PELE}" stroke="{AZ}" stroke-width="4"/>'
    corpo += P.cabeca(cara, 0.0, True, v, False)
    if cara == 'choro':
        corpo += lagrimas(v)
    g += f'<g transform="rotate({ang:.2f} 0 {hy})">{corpo}</g>'
    s += f'<g transform="translate(0 {hop:.2f})">{g}</g>'
    return s, (cn[0], cn[1] + hop)


def muleta(x0, y0, x1, y1, sc=1.0):
    """muleta de axila: topo (x0,y0) até o pé (x1,y1)."""
    a = math.atan2(y1 - y0, x1 - x0)
    L = math.hypot(x1 - x0, y1 - y0)
    s = (f'<g transform="translate({x0:.2f} {y0:.2f}) rotate({math.degrees(a) - 90:.2f})">'
         f'<path d="M -9 6 L -4 {L * 0.72:.2f} M 9 6 L 4 {L * 0.72:.2f}" stroke="{NOITE}" stroke-width="{7 * sc:.2f}" stroke-linecap="round"/>'
         f'<path d="M -9 6 L -4 {L * 0.72:.2f} M 9 6 L 4 {L * 0.72:.2f}" stroke="#C9C9D6" stroke-width="{4 * sc:.2f}" stroke-linecap="round"/>'
         f'<rect x="-14" y="-4" width="28" height="10" rx="5" fill="#3A3A48" stroke="{NOITE}" stroke-width="2.4"/>'
         f'<rect x="-8" y="{L * 0.42:.2f}" width="16" height="7" rx="3" fill="#3A3A48" stroke="{NOITE}" stroke-width="2"/>'
         f'<path d="M 0 {L * 0.72:.2f} L 0 {L - 4:.2f}" stroke="{NOITE}" stroke-width="{8 * sc:.2f}" stroke-linecap="round"/>'
         f'<path d="M 0 {L * 0.72:.2f} L 0 {L - 4:.2f}" stroke="#C9C9D6" stroke-width="{5 * sc:.2f}" stroke-linecap="round"/>'
         f'<rect x="-6" y="{L - 8:.2f}" width="12" height="8" rx="3" fill="#3A3A48" stroke="{NOITE}" stroke-width="2"/></g>')
    return s


def joelho_muleta(x, y, w, h, t, bob=0.0):
    """Joelho (mascote) de atadura, apoiado numa muleta do lado direito. (x,y,w,h) = caixa da arte."""
    s = muleta(x + 0.84 * w, y + 0.52 * h + bob, x + 0.98 * w, y + h, 1.0)
    s += art('joelhoDor', x, y + bob, w, h, t)
    # atadura na 'cabeça' (o joelho)
    cx, cy, r = x + 0.5 * w, y + 0.405 * h + bob, 0.20 * w
    s += (f'<path d="M {cx - r * 1.02:.2f} {cy - r * 0.28:.2f} Q {cx:.2f} {cy - r * 0.6:.2f} {cx + r * 1.02:.2f} {cy - r * 0.28:.2f} '
          f'L {cx + r * 0.98:.2f} {cy + r * 0.06:.2f} Q {cx:.2f} {cy - r * 0.26:.2f} {cx - r * 0.98:.2f} {cy + r * 0.06:.2f} Z" '
          f'fill="{BRANCO}" stroke="{AZ}" stroke-width="2.4" stroke-linejoin="round"/>'
          f'<path d="M {cx + r * 0.55:.2f} {cy - r * 0.42:.2f} l 4 -8 l 5 6 Z" fill="{BRANCO}" stroke="{AZ}" stroke-width="2" stroke-linejoin="round"/>')
    return s


def escada(x, y, n=3, sw=46, sh=22, fill='#C93D0E', fundo=40):
    """escada descendo para a direita; topo do primeiro degrau em (x,y)."""
    s = ''
    bot = y + n * sh + fundo
    for i in range(n):
        xx, yy = x + i * sw, y + i * sh
        s += f'<rect x="{xx:.2f}" y="{yy:.2f}" width="{sw:.2f}" height="{bot - yy:.2f}" fill="{fill}"/>'
    pts = [(x - 0.01, y)]
    for i in range(n):
        pts += [(x + (i + 1) * sw, y + i * sh), (x + (i + 1) * sw, y + (i + 1) * sh)]
    d = 'M ' + ' L '.join(f'{a:.2f} {b:.2f}' for a, b in pts[:-1])
    s += f'<path d="{d}" fill="none" stroke="{NOITE}" stroke-width="2.6" stroke-linejoin="round"/>'
    for i in range(n):
        s += f'<path d="M {x + i * sw + 4:.2f} {y + i * sh + 4:.2f} L {x + (i + 1) * sw - 4:.2f} {y + i * sh + 4:.2f}" stroke="{BRANCO}" stroke-width="2" opacity=".35"/>'
    return s


def tenis_grande(cx, cy, sc, ang_et, rot=0.0):
    """tênis novo grande com a etiqueta R$ 899 pendurada no calcanhar."""
    s = f'<g transform="translate({cx:.2f} {cy:.2f}) rotate({rot:.2f}) scale({sc:.3f})">'
    s += f'<path d="M -14 -6 Q -14 8 2 8 L 22 8 Q 26 -4 8 -8 Z" fill="{NOITE}" transform="translate(1.4 1.8)"/>'
    s += _tenis(0, 0, 0)
    # cadarço e detalhe
    s += (f'<path d="M 3 -6 L 9 -3 M 7 -7 L 13 -4" stroke="{AZ}" stroke-width="1.4" stroke-linecap="round"/>'
          f'<path d="M -10 -1 Q -4 2 4 -1" stroke="#FF6B2C" stroke-width="1.6" fill="none" stroke-linecap="round"/>')
    s += f'<g transform="translate(-13 -3) scale({0.85 / sc:.3f})">{etiqueta(ang_et, -1, W=84, H=44, fs=21)}</g>'
    s += '</g>'
    return s


DIAS_C = ['Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb', 'Dom']


def zz(cx, cy, sc=1.0, op=1.0, color=AZUL):
    return (f'<g opacity="{op:.3f}" transform="translate({cx:.2f} {cy:.2f}) scale({sc:.3f})">'
            + text(-3, 4, 'z', 12, 800, color, 'middle', 0) + text(5, -3, 'z', 9, 800, color, 'middle', 0) + '</g>')


def app_dia(x, y, w, label, on, op=1.0):
    """botão de dia como no app (.dia / .dia.on)."""
    h = w * 1.18
    fill = LARANJA if on else BRANCO
    col = CREME if on else AZUL
    return (f'<g opacity="{op:.3f}"><rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{w * 0.3:.2f}" fill="{fill}" stroke="{AZUL}" stroke-width="2"/>'
            + text(x + w / 2, y + h / 2 + 2.6, label, 7.4, 800, col, 'middle', -0.01) + '</g>')
