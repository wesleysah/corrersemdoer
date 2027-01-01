"""Maratonista fortão (v3): corredor sarado, mesma construção e simetria da Maratonista (arte 'verde' e base.boneco mara).
Sistema de coordenadas igual ao base.boneco: chão em y=0, quadril em x=0, cabeça centrada em (0,-240), r 50.
Traço azul #2547B5 4 px, membros em traço duplo (contorno azul + recheio), cores chapadas. Tudo espelhado em x."""
import math, sys
sys.path.insert(0, '/home/user/resp/tools')
from lib import cl, lerp, IO
import base as Bs

AZ = '#2547B5'
PELE, PELE2 = '#F2BE96', '#E3A77C'      # mesma pele da turma (perna/braço de trás um tom abaixo)
CAB = '#EDBE4A'                         # cabelo loiro
FAIXA = '#EE3B2E'                       # fita vermelha na testa
SHORT, FRISO = '#14296F', '#FF6B2C'     # short noite com friso laranja vivo
MEDALHAS = ((-22, '#EE3B2E'), (22, '#2F6BEA'), (0, '#FF6B2C'))


def membro(pts, cor, wo, wi):
    d = 'M ' + ' L '.join(f'{x:.2f} {y:.2f}' for x, y in pts)
    return (f'<path d="{d}" stroke="{AZ}" stroke-width="{wo}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" stroke="{cor}" stroke-width="{wi}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')


def mao(x, y, cor=PELE, r=10):
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{cor}" stroke="{AZ}" stroke-width="4"/>'


def cabeca(cara='feliz'):
    s = (f'<circle cx="0" cy="-240" r="50" fill="{PELE}" stroke="{AZ}" stroke-width="4"/>'
         # cabelo curto loiro, mesmo desenho da turma, espelhado
         f'<path d="M -49 -252 C -46 -302, 46 -302, 49 -252 C 34 -270, -34 -270, -49 -252 Z" fill="{CAB}" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>'
         # fita na testa
         f'<path d="M -49 -258 Q 0 -280 49 -258 L 48 -246 Q 0 -266 -48 -246 Z" fill="{FAIXA}" stroke="{AZ}" stroke-width="3.4" stroke-linejoin="round"/>'
         # franjinha do lado esquerdo caindo por cima da fita, quase no olho
         f'<path d="M -45 -265 Q -30 -281 -9 -277 L -11 -271 Q -11 -257 -19 -244 Q -26 -255 -43 -260 Z" fill="{CAB}"/>'
         f'<path d="M -43 -260 Q -26 -255 -19 -244 Q -11 -257 -11 -271" stroke="{AZ}" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
         f'<circle cx="-28" cy="-224" r="8" fill="rgba(232,96,80,0.38)"/><circle cx="28" cy="-224" r="8" fill="rgba(232,96,80,0.38)"/>')
    if cara == 'feliz':      # olhos abertos com brilho, sorriso aberto (como a Maratonista)
        for x in (-15, 15):
            s += f'<ellipse cx="{x}" cy="-240" rx="5.4" ry="7" fill="{AZ}"/><circle cx="{x + 1.8}" cy="-242.5" r="2" fill="#fff"/>'
        s += (f'<path d="M -15 -224 Q 0 -204 15 -224 Z" fill="{AZ}" stroke="{AZ}" stroke-width="3" stroke-linejoin="round"/>'
              f'<path d="M -10 -222 L 10 -222" stroke="#fff" stroke-width="4"/>')
    else:                    # 'alegre': olhos fechados de alegria
        s += (f'<path d="M -22 -238 Q -15 -247 -8 -238" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
              f'<path d="M 8 -238 Q 15 -247 22 -238" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
              f'<path d="M -15 -224 Q 0 -204 15 -224 Z" fill="{AZ}" stroke="{AZ}" stroke-width="3" stroke-linejoin="round"/>'
              f'<path d="M -10 -222 L 10 -222" stroke="#fff" stroke-width="4"/>')
    return s


def tronco(dy=0.0, sw=0.0):
    """peito e barriga de fora (sarado), ombros em V suave, gominhos e as 3 medalhas da Maratonista."""
    y = lambda v: v + dy
    s = (f'<path d="M -38 {y(-190)} Q -38 {y(-206)} -22 {y(-206)} L 22 {y(-206)} Q 38 {y(-206)} 38 {y(-190)} '
         f'L 32 {y(-124)} Q 31 {y(-114)} 20 {y(-114)} L -20 {y(-114)} Q -31 {y(-114)} -32 {y(-124)} Z" '
         f'fill="{PELE}" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>')
    # peitoral (curvas curtas espelhadas) e gominhos (3 pares)
    s += (f'<path d="M -27 {y(-158)} Q -15 {y(-152)} -4 {y(-157)} M 27 {y(-158)} Q 15 {y(-152)} 4 {y(-157)}" '
          f'stroke="{AZ}" stroke-width="3" fill="none" stroke-linecap="round" opacity="0.55"/>')
    s += (f'<path d="M 0 {y(-150)} L 0 {y(-118)} '
          + ' '.join(f'M -15 {y(yy)} L -5 {y(yy)} M 5 {y(yy)} L 15 {y(yy)}' for yy in (-140, -129))
          + f'" stroke="{AZ}" stroke-width="3" fill="none" stroke-linecap="round" opacity="0.55"/>')
    for cx_, rib in MEDALHAS:
        cy_ = -170 if cx_ else -162
        mx, my = cx_ + sw, y(cy_)
        s += (f'<path d="M {cx_ - 10} {y(-207)} L {mx:.2f} {my - 8:.2f} L {cx_ + 10} {y(-207)}" fill="none" stroke="{rib}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
              f'<circle cx="{mx:.2f}" cy="{my:.2f}" r="11" fill="#F6C431" stroke="{AZ}" stroke-width="3.2"/>'
              f'<circle cx="{mx:.2f}" cy="{my:.2f}" r="4.5" fill="none" stroke="#D99A12" stroke-width="2"/>')
    return s


def short(dy=0.0):
    y = lambda v: v + dy
    return (f'<path d="M -34 {y(-122)} L 34 {y(-122)} L 37 {y(-90)} L 4 {y(-90)} L 0 {y(-100)} L -4 {y(-90)} L -37 {y(-90)} Z" '
            f'fill="{SHORT}" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>'
            f'<path d="M -27 {y(-120)} L -29 {y(-93)} M 27 {y(-120)} L 29 {y(-93)}" stroke="{FRISO}" stroke-width="4" stroke-linecap="round"/>')


def tenis_frente(x, d=1):
    """tênis visto de frente, igual ao da arte 'verde' (d = -1 espelha)."""
    s = (f'<path d="M -15 -22 Q -15 -8 1 -8 L 21 -8 Q 25 -20 7 -24 Z" fill="#FFFDF8" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>'
         f'<path d="M -13 -12 L 21 -12" stroke="{FRISO}" stroke-width="4"/>')
    return f'<g transform="translate({x} 0) scale({d} 1)">{s}</g>'


def sombra(rx=56):
    return f'<ellipse cx="0" cy="0" rx="{rx}" ry="9" fill="{AZ}" opacity="0.16"/>'


def frente(cara='feliz'):
    s = sombra()
    for d in (-1, 1):
        s += membro([(14 * d, -96), (15 * d, -16)], PELE, 27, 19)
    s += tenis_frente(-14, -1) + tenis_frente(14, 1)
    for d in (-1, 1):   # braços soltos, saindo do ombro, cotovelo levemente para fora
        s += membro([(38 * d, -182), (50 * d, -146), (50 * d, -116)], PELE, 29, 21) + mao(50 * d, -116)
    s += tronco() + short()
    return s + cabeca(cara)


def comemora(cara='alegre'):
    """duplo bíceps de alegria, mesmo braço da Maratonista no joinha, espelhado."""
    s = sombra()
    for d in (-1, 1):
        s += membro([(14 * d, -96), (15 * d, -16)], PELE, 27, 19)
    s += tenis_frente(-14, -1) + tenis_frente(14, 1)
    for d in (-1, 1):
        sh, el, hd = (38 * d, -182), (74 * d, -172), (78 * d, -220)
        # bíceps: volume suave por cima do braço
        bx, by = (sh[0] + el[0]) / 2, -186
        s += (f'<path d="M {sh[0]:.2f} {sh[1]} L {el[0]:.2f} {el[1]} L {hd[0]:.2f} {hd[1]}" stroke="{AZ}" stroke-width="29" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
              f'<ellipse cx="{bx:.2f}" cy="{by}" rx="15" ry="11" fill="{PELE}" stroke="{AZ}" stroke-width="4"/>'
              f'<path d="M {sh[0]:.2f} {sh[1]} L {el[0]:.2f} {el[1]} L {hd[0]:.2f} {hd[1]}" stroke="{PELE}" stroke-width="21" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
              + mao(hd[0], hd[1], r=11))
    s += tronco() + short()
    return s + cabeca(cara)


def brilhos(cx, cy, r, n=6, cor='#FFE14A'):
    s = ''
    for i in range(n):
        a = math.radians(-90 + (i - (n - 1) / 2) * (150 / max(1, n - 1)))
        x0, y0 = cx + math.cos(a) * r, cy + math.sin(a) * r
        x1, y1 = cx + math.cos(a) * (r + 22), cy + math.sin(a) * (r + 22)
        s += f'<path d="M {x0:.2f} {y0:.2f} L {x1:.2f} {y1:.2f}" stroke="{cor}" stroke-width="6" stroke-linecap="round"/>'
    return s


# ---------- corredor fininho de elite (cena do mito): mesma mecânica, corpo bem magro
FINO_CAB, FINO_REG, FINO_SHORT = '#5A3418', '#FFFDF8', '#2F6BEA'


def cabeca_fino():
    return (f'<circle cx="0" cy="-240" r="44" fill="{PELE}" stroke="{AZ}" stroke-width="4"/>'
            f'<path d="M -43 -250 C -40 -292, 40 -292, 43 -250 C 30 -266, -30 -266, -43 -250 Z" fill="{FINO_CAB}" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>'
            f'<circle cx="-24" cy="-226" r="7" fill="rgba(232,96,80,0.30)"/><circle cx="24" cy="-226" r="7" fill="rgba(232,96,80,0.30)"/>'
            f'<circle cx="-13" cy="-240" r="4.6" fill="{AZ}"/><circle cx="13" cy="-240" r="4.6" fill="{AZ}"/>'
            f'<path d="M -9 -221 Q 0 -215 9 -221" stroke="{AZ}" stroke-width="4" fill="none" stroke-linecap="round"/>')


def tronco_fino(dy=0.0):
    y = lambda v: v + dy
    return (f'<path d="M -22 {y(-190)} Q -22 {y(-202)} -11 {y(-202)} L 11 {y(-202)} Q 22 {y(-202)} 22 {y(-190)} '
            f'L 20 {y(-118)} L -20 {y(-118)} Z" fill="{FINO_REG}" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>'
            f'<rect x="-13" y="{y(-166)}" width="26" height="20" rx="4" fill="#FFE14A" stroke="{AZ}" stroke-width="3"/>'
            f'<path d="M -6 {y(-159)} L 6 {y(-159)} M -6 {y(-153)} L 2 {y(-153)}" stroke="{AZ}" stroke-width="2.4" stroke-linecap="round"/>'
            f'<path d="M -23 {y(-121)} L 23 {y(-121)} L 24 {y(-96)} L 3 {y(-96)} L 0 {y(-104)} L -3 {y(-96)} L -24 {y(-96)} Z" '
            f'fill="{FINO_SHORT}" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>')


def corre(pas, v, cara='feliz', tipo='fortao'):
    """correndo: mesma mecânica do base.boneco (Maratonista). tipo 'fortao' ou 'fino' (corredor de elite magrinho)."""
    fino = tipo == 'fino'
    P = pas.params(v)
    T, Ll, Lp, lift, heel, vel = P['T'], P['Lland'], P['Lpush'], P['lift'], P['heel'], P['vel']
    duty = cl((Ll + Lp) / (vel * T), 0.18, 0.48)
    ph = pas.fase(v)
    pa, pb = ph % 1, (ph + 0.5) % 1
    bob = 4 * math.cos(2 * math.pi * 2 * (pa - duty / 2)) * cl(P['k'] * 3)
    hy = Bs.HIP_Y + bob
    legs = []
    for p_, hx in ((pb, -9), (pa, 10)):
        x, y, rot = Bs._pe(p_, Ll, Lp, duty, lift, heel)
        kn, ank = Bs._ik(hx, hy, x + hx * 0.3, -9 - y)
        legs.append((p_, hx, kn, ank, rot))
    s = f'<ellipse cx="6" cy="2" rx="{48 if fino else 58}" ry="8" fill="{AZ}" opacity="0.14"/>'
    LW = (17, 10) if fino else (24, 16)
    AW = (16, 9.5) if fino else (26, 18)
    for i, (p_, hx, kn, ank, rot) in enumerate(legs):
        s += membro([(hx, hy), kn, ank], PELE2 if i == 0 else PELE, *LW)
        s += Bs._tenis(ank[0] + 6, ank[1] + 1, rot)
    fa_ = cl((legs[1][3][0] + Lp) / (Ll + Lp + 1e-6))
    fb_ = cl((legs[0][3][0] + Lp) / (Ll + Lp + 1e-6))
    SH = 20 if fino else 36

    def braco(lado, up, cor):
        el = (lerp(SH + 22, SH + 20, up) * lado, lerp(-150, -160, up) + bob)
        hd = (lerp(SH + 14, SH + 46, up) * lado, lerp(-122, -186, up) + bob)
        sh = (SH * lado, -180 + bob)
        return membro([sh, el, hd], cor, *AW) + mao(hd[0], hd[1], cor, 7 if fino else 10)
    corpo = braco(-1, IO(fa_), PELE2)
    if fino:
        corpo += tronco_fino(bob)
    else:
        corpo += tronco(bob, 3 * math.sin(2 * math.pi * 2 * pa + 0.8))
        corpo += short(bob)
    corpo += braco(1, IO(fb_), PELE)
    cab = cabeca_fino() if fino else cabeca(cara)
    corpo += f'<g transform="translate(0 {bob * 1.15:.2f}) rotate({2.5 * math.sin(2 * math.pi * 2 * pa):.2f} 0 -200)">{cab}</g>'
    s += f'<g transform="rotate(4 0 {hy:.2f}) translate(0 {Bs.DY_CORPO})">{corpo}</g>'
    return s


def corredor(pas, v, x, gy, sc, **kw):
    return f'<g transform="translate({x:.2f} {gy:.2f}) scale({sc})">{corre(pas, v, **kw)}</g>'
