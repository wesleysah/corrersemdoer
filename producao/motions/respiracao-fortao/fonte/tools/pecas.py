import sys
"""Peças novas do roteiro 9: boneco parado com pontada, pastel, garrafa, relógio, cardápio proibido etc."""
import math
from lib import *
from base import _membro, _tenis, _cabeca, AZ, AMA, SHORT, PELE as PELE_, CAB
from props import fones, notinhas, etiqueta


def cara_extra(cara):
    """rostos que o boneco do pace não tem."""
    if cara == 'dor':
        return (f'<path d="M -24 -247 L -11 -240 L -24 -233" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<path d="M 24 -247 L 11 -240 L 24 -233" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<path d="M -16 -216 Q -10 -224 -4 -216 Q 2 -208 8 -216 Q 13 -223 17 -216" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round"/>')
    if cara == 'sopro':      # bochecha cheia soltando o ar devagar
        return (f'<path d="M -22 -238 Q -15 -245 -8 -238" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
                f'<path d="M 8 -238 Q 15 -245 22 -238" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
                f'<circle cx="7" cy="-216" r="6" fill="{AZ}"/>')
    if cara == 'comendo':
        return (f'<path d="M -22 -238 Q -15 -247 -8 -238" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
                f'<path d="M 8 -238 Q 15 -247 22 -238" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
                f'<path d="M -12 -218 Q 0 -210 12 -218" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round"/>')
    return ''


def cabeca(cara, suor=0.0, gordo=False, v=0.0, musica=True):
    base_c = cara if cara in ('feliz', 'cansado', 'firme') else 'nenhuma'
    s = _cabeca(base_c, suor, gordo=False, v=v) if not gordo else _cabeca(base_c, suor, gordo=True, v=v)
    if not musica and gordo:
        # tira as notinhas (fone continua)
        s = _cabeca(base_c, suor, gordo=False, v=v)
        s = s.replace(f'fill="{PELE}"', f'fill="{PELE}"', 1)
        s += f'<g transform="translate(0 -240)">{fones(54)}</g>'
    return s + cara_extra(cara)


def parado(v, cara='dor', gordo=True, curva=0.0, mao=1.0, ofego=0.0, camisa=None, musica=True, outra='joelho', tremor=0.0, frente=True, extra='', pes=None):
    """boneco parado de perfil (olhando para a direita), curvado para a frente com a mão na lateral da barriga.
    curva: 0 em pé, 1 curvado. mao: 0 braço solto, 1 mão apertando a lateral. outra: 'joelho' (mão no joelho) ou 'solta'."""
    if camisa is None: camisa = LARANJA_V if gordo else AMA
    G = 14 if gordo else 0
    resp = math.sin(v * 2 * math.pi * 0.9) * ofego          # respiração ofegante
    jit = math.sin(v * 55) * 1.4 * tremor
    hy = -110
    s = f'<ellipse cx="4" cy="2" rx="52" ry="8" fill="{AZ}" opacity="0.14"/>'
    # pernas (levemente afastadas)
    for i, (hx, ax_) in enumerate(((-10, -16), (10, 14))):
        kn = (hx + 6 * curva, -58)
        ay_ = -9
        if pes is not None:
            # pés em posições dadas (coordenadas do boneco): joelho por IK, dobrando para a frente
            ax_, ay_ = pes[i]
            L1, L2 = 52.0, 50.0
            dx, dy = ax_ - hx, ay_ - hy
            d = math.hypot(dx, dy)
            if d >= L1 + L2 - 0.5:
                kn = (hx + dx * L1 / (L1 + L2), hy + dy * L1 / (L1 + L2))
            else:
                a = math.acos(max(-1, min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))))
                base_ang = math.atan2(dy, dx)
                ang_k = base_ang - a      # joelho para a frente (+x) quando a perna desce
                kn = (hx + L1 * math.cos(ang_k), hy + L1 * math.sin(ang_k))
        s += _membro([(hx, hy), kn, (ax_, ay_)], '#E3A77C' if i == 0 else PELE)
        s += _tenis(ax_ + 6, ay_ + 1, 0)
        if gordo and i == 0 and getattr(sys.modules.get('base'), 'ETIQUETA', True):
            _b = sys.modules.get('base')
            _a = 8 + 4 * math.sin(v * 2.3)
            _e = _b.eti(_a, -1, W=70, H=36, fs=17) if _b else etiqueta(_a, -1, W=70, H=36, fs=17)
            s += f'<g transform="translate({ax_ - 6:.2f} {ay_ + 5:.2f})">{_e}</g>'
    ang = 26 * curva + jit
    corpo = ''
    # braço de trás (mão no joelho ou solto)
    sh_b = (-(30 + G) * 0.4, -178)
    if outra == 'joelho':
        hd_b = (40, -84)          # em coordenadas giradas, perto do joelho da frente
        el_b = (lerp(-4, 18, curva), -128)
    elif outra == 'mesa':     # braço esquerdo apoiado na mesa: desenhado depois do tronco
        el_b = hd_b = None
    else:
        el_b = (-34 - G, -140)
        hd_b = (-30 - G, -104)
    if hd_b is not None:
        corpo += _membro([sh_b, el_b, hd_b], camisa, 26, 18) + f'<circle cx="{hd_b[0]:.2f}" cy="{hd_b[1]:.2f}" r="10" fill="{PELE}" stroke="{AZ}" stroke-width="4"/>'
    corpo += (f'<path d="M -36 -118 L 36 -118 L 38 -86 L 4 -86 L 0 -96 L -4 -86 L -38 -86 Z" fill="{SHORT}" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>')
    sx_ = 1 + 0.03 * resp
    if gordo:
        tronco = (f'<path d="M -46 -202 Q -80 -150 -60 -108 Q 4 -90 64 -108 Q 86 -154 46 -202 Q 0 -216 -46 -202 Z" fill="{camisa}" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>'
                  f'<path d="M -40 -136 Q 6 -118 50 -136" stroke="#B5502A" stroke-width="3" fill="none" stroke-linecap="round" opacity=".55"/>')
    else:
        tronco = (f'<rect x="-40" y="-202" width="80" height="90" rx="30" fill="{camisa}" stroke="{AZ}" stroke-width="4"/>'
                  f'<rect x="-18" y="-172" width="36" height="26" rx="5" fill="#FFFDF8" stroke="{AZ}" stroke-width="3"/>'
                  f'<path d="M -10 -162 L 10 -162 M -10 -155 L 4 -155" stroke="{AZ}" stroke-width="2.6" stroke-linecap="round"/>')
    corpo += f'<g transform="translate(0 -110) scale({sx_:.4f} 1) translate(0 110)">{tronco}</g>'
    # braço da frente: da posição solta até a mão apertando a lateral da barriga
    sh = ((30 + G) * 0.55, -180)
    hd = (lerp(40 + G, 44 + G, mao), lerp(-104, -138, mao))
    el = (lerp(46 + G, 66 + G, mao), lerp(-142, -150, mao))
    if outra == 'mesa':
        corpo += (_membro([(-40 - G * 0.4, -186), (-72 - G * 0.3, -136), (-34, -108)], camisa, 26, 18)
                  + f'<circle cx="-34" cy="-108" r="10.5" fill="{PELE}" stroke="{AZ}" stroke-width="4"/>')
    if frente:
        corpo += _membro([sh, el, hd], camisa, 26, 18) + f'<circle cx="{hd[0]:.2f}" cy="{hd[1]:.2f}" r="10.5" fill="{PELE}" stroke="{AZ}" stroke-width="4"/>'
    corpo += f'<g transform="translate(0 {-2 * resp:.2f})">{cabeca(cara, 0.0, gordo, v, musica)}</g>'
    corpo += extra
    s += f'<g transform="rotate({ang:.2f} 0 {hy})">{corpo}</g>'
    return s


def pontada_fx(x, y, p, v, r=22):
    """raio vermelho de pontada (zigue-zague) e ondas de impacto em (x,y)."""
    if p <= 0: return ''
    s = ''
    for i in range(3):
        q = ((v * 1.6 + i / 3) % 1)
        s += f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r * (0.6 + 1.3 * q):.2f}" fill="none" stroke="{VERMELHO}" stroke-width="{3.2 * (1 - q):.2f}" opacity="{(1 - q) * cl(p * 2):.3f}"/>'
    sc = B(p) * (1 + 0.08 * math.sin(v * 18))
    zz = (f'<path d="M -9 -16 L 5 -4 L -3 0 L 10 16 L -8 3 L 1 -1 Z" fill="{VERMELHO}" stroke="{NOITE}" stroke-width="2.6" stroke-linejoin="round"/>')
    s += f'<g transform="translate({x:.2f} {y:.2f}) scale({sc * r / 18:.4f}) rotate(-12)">{zz}</g>'
    return s


def pastel(cx, cy, sc=1.0, mordida=0.0, vapor=0.0, v=0.0):
    """pastel de feira em meia lua, com borda de garfo."""
    s = ''
    path = 'M -38 8 Q -40 -30 0 -32 Q 40 -30 38 8 Z'
    s += f'<path d="{path}" fill="{NOITE}" transform="translate(3 4)"/>'
    if mordida > 0:
        # mordida: recorte de círculos no canto direito
        r = 10 * mordida
        s += (f'<mask id="mord"><rect x="-60" y="-60" width="120" height="120" fill="white"/>'
              f'<circle cx="34" cy="-16" r="{r:.2f}" fill="black"/><circle cx="26" cy="-26" r="{r * 0.9:.2f}" fill="black"/></mask>')
        m = ' mask="url(#mord)"'
    else:
        m = ''
    body = f'<path d="{path}" fill="#F3B23A" stroke="{NOITE}" stroke-width="3" stroke-linejoin="round"/>'
    body += f'<path d="M -30 -4 Q -18 -20 4 -22" stroke="#FFE08A" stroke-width="4" fill="none" stroke-linecap="round"/>'
    for i in range(9):
        x = -34 + i * 8.5
        body += f'<path d="M {x:.2f} 8 L {x:.2f} 2" stroke="{NOITE}" stroke-width="2.4" stroke-linecap="round"/>'
    s += f'<g{m}>{body}</g>'
    if vapor > 0:
        for i, dx in enumerate((-14, 2, 18)):
            q = (v * 0.8 + i * 0.33) % 1
            s += (f'<path d="M {dx} {-36 - 18 * q:.2f} q 5 -6 0 -12 q -5 -6 0 -12" stroke="{CREME}" stroke-width="3" fill="none" stroke-linecap="round" '
                  f'opacity="{vapor * (1 - q) * 0.9:.3f}"/>')
    return f'<g transform="translate({cx:.2f} {cy:.2f}) scale({sc:.4f})">{s}</g>'


def relogio(cx, cy, r, prog, label=None):
    """relógio: ponteiro varre prog (0..1 = duas horas)."""
    s = f'<circle cx="{cx + 3:.2f}" cy="{cy + 4:.2f}" r="{r}" fill="{NOITE}"/>'
    s += f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r}" fill="{BRANCO}" stroke="{NOITE}" stroke-width="3"/>'
    if prog > 0:
        a1 = -math.pi / 2 + 2 * math.pi * min(prog, 0.999) * (2 / 12)
        x1, y1 = cx + (r - 5) * math.cos(a1), cy + (r - 5) * math.sin(a1)
        large = 0
        s += f'<path d="M {cx:.2f} {cy:.2f} L {cx:.2f} {cy - r + 5:.2f} A {r - 5} {r - 5} 0 {large} 1 {x1:.2f} {y1:.2f} Z" fill="{AMARELO_C}"/>'
    for i in range(12):
        a = 2 * math.pi * i / 12
        s += f'<circle cx="{cx + (r - 6) * math.sin(a):.2f}" cy="{cy - (r - 6) * math.cos(a):.2f}" r="1.6" fill="{AZUL}"/>'
    a = -math.pi / 2 + 2 * math.pi * prog * 2      # ponteiro dos minutos dá 2 voltas
    s += f'<path d="M {cx:.2f} {cy:.2f} L {cx + (r - 9) * math.cos(a):.2f} {cy + (r - 9) * math.sin(a):.2f}" stroke="{AZUL}" stroke-width="3" stroke-linecap="round"/>'
    a = -math.pi / 2 + 2 * math.pi * prog * (2 / 12)
    s += f'<path d="M {cx:.2f} {cy:.2f} L {cx + (r - 15) * math.cos(a):.2f} {cy + (r - 15) * math.sin(a):.2f}" stroke="{AZUL}" stroke-width="3.6" stroke-linecap="round"/>'
    s += f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="3" fill="{AZUL}"/>'
    return s


def garrafa(cx, cy, sc=1.0, rot=0.0, nivel=0.7):
    """squeeze de água."""
    s = f'<rect x="-14" y="-28" width="28" height="52" rx="9" fill="{NOITE}" transform="translate(3 4)"/>'
    s += f'<clipPath id="gar{int(cx)}{int(cy)}"><rect x="-14" y="-28" width="28" height="52" rx="9"/></clipPath>'
    s += f'<rect x="-14" y="-28" width="28" height="52" rx="9" fill="{BRANCO}"/>'
    h = 52 * nivel
    s += f'<rect x="-14" y="{24 - h:.2f}" width="28" height="{h:.2f}" fill="#8CCBEF" clip-path="url(#gar{int(cx)}{int(cy)})"/>'
    s += f'<rect x="-14" y="-28" width="28" height="52" rx="9" fill="none" stroke="{NOITE}" stroke-width="3"/>'
    s += f'<rect x="-8" y="-38" width="16" height="11" rx="3" fill="{AZUL}" stroke="{NOITE}" stroke-width="2.6"/>'
    s += f'<rect x="-3" y="-45" width="6" height="8" rx="2" fill="{AZUL}" stroke="{NOITE}" stroke-width="2.2"/>'
    s += f'<path d="M -14 -6 L 14 -6" stroke="{NOITE}" stroke-width="2" opacity=".35"/>'
    return f'<g transform="translate({cx:.2f} {cy:.2f}) rotate({rot:.2f}) scale({sc:.4f})">{s}</g>'


def gota(x, y, sc=1.0, op=1.0):
    return (f'<path d="M {x:.2f} {y - 7 * sc:.2f} Q {x + 5 * sc:.2f} {y:.2f} {x:.2f} {y + 3 * sc:.2f} Q {x - 5 * sc:.2f} {y:.2f} {x:.2f} {y - 7 * sc:.2f} Z" '
            f'fill="#8CCBEF" stroke="{AZUL}" stroke-width="1.8" opacity="{op:.3f}"/>')


def caracol(cx, cy, sc=1.0, v=0.0):
    """caracol simpático: começar devagar."""
    wob = 1.5 * math.sin(v * 4)
    s = (f'<path d="M -30 10 Q -32 -2 -18 -2 L 22 -2 Q 32 -2 34 -14 L 38 -24" stroke="{NOITE}" stroke-width="3" fill="{PELE}" stroke-linejoin="round" stroke-linecap="round"/>'
         f'<path d="M -30 10 L 26 10 Q 36 10 34 -2" fill="{PELE}" stroke="{NOITE}" stroke-width="3" stroke-linejoin="round"/>'
         f'<path d="M 34 -14 L 30 -28 M 38 -14 L 42 -27" stroke="{NOITE}" stroke-width="2.4" stroke-linecap="round"/>'
         f'<circle cx="30" cy="-29" r="2.6" fill="{NOITE}"/><circle cx="42" cy="-28" r="2.6" fill="{NOITE}"/>'
         f'<circle cx="-4" cy="-14" r="20" fill="{AMARELO_C}" stroke="{NOITE}" stroke-width="3"/>'
         f'<path d="M -4 -14 m -11 0 a 11 11 0 1 1 11 11 a 7 7 0 1 1 -7 -7 a 3.5 3.5 0 1 1 3.5 3.5" fill="none" stroke="{NOITE}" stroke-width="2.6" stroke-linecap="round"/>')
    return f'<g transform="translate({cx:.2f} {cy + wob:.2f}) scale({sc:.4f})">{s}</g>'


def carimbo(cx, cy, label, p, rot=-10, size=26, color=VERMELHO):
    """carimbo PROIBIDO batendo."""
    if p <= 0: return ''
    sc = lerp(1.9, 1.0, E(p))
    op = cl(p * 3)
    w = tw(label, size, 800, 0.04) + 28
    h = size * 1.75
    s = (f'<rect x="{-w / 2:.2f}" y="{-h / 2:.2f}" width="{w:.2f}" height="{h:.2f}" rx="9" fill="{BRANCO}" fill-opacity=".86" stroke="{color}" stroke-width="4"/>'
         f'<rect x="{-w / 2 + 5:.2f}" y="{-h / 2 + 5:.2f}" width="{w - 10:.2f}" height="{h - 10:.2f}" rx="6" fill="none" stroke="{color}" stroke-width="1.8"/>'
         + text(0, size * 0.36, label, size, 800, color, 'middle', 0.04))
    return f'<g opacity="{op:.3f}" transform="translate({cx:.2f} {cy:.2f}) rotate({rot}) scale({sc:.4f})">{s}</g>'


def seta_envio(cx, cy, sc=1.0, color=AZUL):
    """aviãozinho de papel (compartilhar)."""
    s = (f'<path d="M -11 -1 L 12 -10 L 4 12 L 1 3 Z" fill="{BRANCO}" stroke="{color}" stroke-width="2.4" stroke-linejoin="round"/>'
         f'<path d="M 1 3 L 12 -10" stroke="{color}" stroke-width="2" stroke-linecap="round"/>')
    return f'<g transform="translate({cx:.2f} {cy:.2f}) scale({sc:.4f})">{s}</g>'


def ar(x, y, p, sc=1.0):
    """baforada de ar saindo (respiração)."""
    if p <= 0 or p >= 1: return ''
    op = math.sin(math.pi * p)
    s = ''
    for i, (dx, dy, r) in enumerate(((0, 0, 7), (12, -4, 9), (26, -2, 7))):
        q = cl(p * 1.4 - i * 0.15)
        s += f'<circle cx="{x + (dx + 14 * q) * sc:.2f}" cy="{y + dy * sc:.2f}" r="{r * sc * (0.5 + 0.5 * q):.2f}" fill="{BRANCO}" stroke="{AZUL}" stroke-width="2" opacity="{op * cl(q * 3):.3f}"/>'
    return s


def braco_garfo(gordo, up, camisa=None):
    """braço da frente saindo do ombro direito, cotovelo sempre para fora (IK de dois segmentos),
    levando a garfada à boca. up: 0 mão apoiada na beira da mesa, 1 garfo na boca. Coordenadas locais do boneco parado."""
    if camisa is None: camisa = LARANJA_V if gordo else AMA
    G = 14 if gordo else 0
    sx, sy = 40 + G * 0.4, -186.0
    # cotovelo guiado: quase reto para baixo com a mão na mesa, abrindo para fora e para baixo na garfada
    ea = math.radians(lerp(78, 32, up))
    ex, ey = sx + 52 * math.cos(ea), sy + 52 * math.sin(ea)
    hx, hy = lerp(96, 34, up), lerp(-108, -198, up)
    fa = math.radians(lerp(-172, -140, up))
    fx, fy = hx + 30 * math.cos(fa), hy + 30 * math.sin(fa)
    s = _membro([(sx, sy), (ex, ey), (hx, hy)], camisa, 26, 18)
    s += f'<path d="M {hx:.2f} {hy:.2f} L {fx:.2f} {fy:.2f}" stroke="{AZ}" stroke-width="5" stroke-linecap="round"/>'
    s += (f'<g transform="translate({fx:.2f} {fy:.2f}) rotate({math.degrees(fa) + 90:.2f})">'
          f'<rect x="-11" y="-14" width="22" height="14" rx="4" fill="#E9B45C" stroke="{AZ}" stroke-width="3"/>'
          f'<path d="M -11 -7 L 11 -7" stroke="#B5502A" stroke-width="3"/></g>')
    s += f'<circle cx="{hx:.2f}" cy="{hy:.2f}" r="11" fill="{PELE}" stroke="{AZ}" stroke-width="4"/>'
    return s
