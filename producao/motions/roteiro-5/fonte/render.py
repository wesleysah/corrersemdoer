"""Roteiro 5 - A mola que você tem no calcanhar. Cada quadro é função pura do tempo t."""
import sys, math, os
sys.path.insert(0, '/home/user/m5/tools')
from lib import *

OFF = 0.25          # narração começa em t = OFF
FECHO = 41.25       # tempo de voz em que entra o fecho
CTA_V = 41.40       # narração do CTA (cta_raw.mp3) começa aqui; 'Começa' em +2.40
DUR = OFF + 47.0    # duração total (s)

# cenas em tempo de voz: (nome, início, fim, fundo)
CENAS = [('s1', -1.0, 4.90, 'A'), ('s2', 4.90, 9.85, 'L'), ('s3', 9.85, 16.85, 'A'),
         ('s4', 16.85, 23.62, 'L'), ('s5', 23.62, 33.72, 'A'), ('s6', 33.72, 38.30, 'A'),
         ('s7', 38.30, FECHO, 'A'), ('fecho', FECHO, 99, 'A')]
WIPE_C = (180, 352)


def k(t):
    return t - OFF


# ------------------------------------------------------------------ tênis e mola
def tenis_paths(sw=4.5):
    up = ('M -26 -2 C -32 10 -34 24 -30 30 L 80 30 C 96 30 99 16 86 9 C 64 -1 40 -8 18 -14 '
          'C 12 -9 6 -6 -2 -5 C -12 -4 -20 -4 -26 -2 Z')
    s = f'<path d="M -34 27 L 90 27 C 103 27 103 41 90 41 L -27 41 C -39 41 -41 27 -34 27 Z" fill="{LARANJA_V}" stroke="{AZUL}" stroke-width="{sw}" stroke-linejoin="round"/>'
    s += f'<path d="{up}" fill="{BRANCO}" stroke="{AZUL}" stroke-width="{sw}" stroke-linejoin="round"/>'
    s += f'<path d="M -18 18 C 10 6 34 4 62 18" fill="none" stroke="{LARANJA_V}" stroke-width="{sw * 1.3}" stroke-linecap="round"/>'
    for i in range(3):
        x = 22 + i * 12
        s += f'<path d="M {x} {-10 + i * 3.2} l 7 6" stroke="{AZUL}" stroke-width="{sw * .7}" stroke-linecap="round"/>'
    return s


def coil(ax, ay, hx, hy, n=6.5, amp=11, wob=0.0, t=0.0, sag=0.0, glow=0.0, col=AMARELO, sw=5.0):
    """mola entre A e H. sag curva o eixo (mola frouxa), wob faz tremer."""
    dx, dy = hx - ax, hy - ay
    L = math.hypot(dx, dy) or 1
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    pts = []
    N = 140
    for i in range(N + 1):
        s = i / N
        e = cl(min(s, 1 - s) / 0.09)
        a = amp * e * (1 + wob * 0.35 * math.sin(t * 9 + s * 5))
        off = a * math.sin(2 * math.pi * n * s)
        bend = sag * math.sin(math.pi * s) + wob * 3 * math.sin(t * 7 + s * 3) * math.sin(math.pi * s)
        x = ax + dx * s + px * (off + bend)
        y = ay + dy * s + py * (off + bend)
        pts.append(f'{x:.2f} {y:.2f}')
    d = 'M ' + ' L '.join(pts)
    out = ''
    if glow > 0:
        out += f'<path d="{d}" fill="none" stroke="{AMARELO_C}" stroke-width="{sw * 4.2:.2f}" stroke-linecap="round" stroke-linejoin="round" opacity="{0.45 * glow:.3f}"/>'
    out += f'<path d="{d}" fill="none" stroke="{AZUL}" stroke-width="{sw + 4.5:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
    out += f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
    return out


def faisca(x, y, r, op=1.0, rot=0):
    d = f'M 0 {-r} Q {r * .18} {-r * .18} {r} 0 Q {r * .18} {r * .18} 0 {r} Q {-r * .18} {r * .18} {-r} 0 Q {-r * .18} {-r * .18} 0 {-r} Z'
    return f'<path d="{d}" transform="translate({x:.2f} {y:.2f}) rotate({rot:.1f})" fill="{AMARELO_C}" stroke="{AZUL}" stroke-width="2.4" stroke-linejoin="round" opacity="{op:.3f}"/>'


def perna(t, ang=0.0, mola=None, calf=1.0, sw=4.5):
    """perna vista de lado (pé para a direita). Origem = tornozelo. ang: giro do pé (+ calcanhar desce)."""
    mola = mola or {}
    s = ''
    # pele (canela + panturrilha)
    bx = lambda x: x if x >= -16 else -16 + (x + 16) * calf
    skin = (f'M {bx(-30):.1f} -260 C {bx(-62):.1f} -200 {bx(-70):.1f} -130 {bx(-44):.1f} -86 '
            f'C {bx(-32):.1f} -64 -22 -32 -17 -4 L 15 -2 C 18 -70 24 -170 28 -260 Z')
    s += f'<path d="{skin}" fill="{PELE}" stroke="{AZUL}" stroke-width="{sw}" stroke-linejoin="round"/>'
    # sombra da panturrilha
    s += f'<path d="M {bx(-46):.1f} -190 C {bx(-52):.1f} -150 {bx(-46):.1f} -118 {bx(-34):.1f} -98" fill="none" stroke="#D99A6E" stroke-width="{sw * 1.6}" stroke-linecap="round" opacity=".55"/>'
    # pé (gira em torno do tornozelo)
    sh = tenis_paths(sw)
    s += f'<g transform="rotate({ang:.2f})">{sh}</g>'
    # ponto do calcanhar (no tênis) após rotação
    a = math.radians(ang)
    hx0, hy0 = -27, -1
    hx = hx0 * math.cos(a) - hy0 * math.sin(a)
    hy = hx0 * math.sin(a) + hy0 * math.cos(a)
    ax, ay = bx(-42) - 2, -92
    s += coil(ax, ay, hx, hy - 2, t=t, **mola)
    return s, (ax, ay, hx, hy)


# ------------------------------------------------------------------ peças
def card(x, y, w, h, titulo, size=21, sw=3):
    s = rrect(x, y, w, h, 22, BRANCO, NOITE, sw, (6, 7))
    s += text(x + w / 2, y + 36, titulo, size, 800, AZUL, 'middle', -0.04)
    return s


def tag(x, y, label, p, side='l', to=None, fill=BRANCO, size=14):
    """etiqueta com fio até 'to'."""
    if p <= 0: return ''
    sc = B(p)
    s = ''
    if to is not None:
        lp = E(seg(p, 0.25, 0.75))
        ex, ey = lerp(x, to[0], lp), lerp(y, to[1], lp)
        s += f'<path d="M {x:.2f} {y:.2f} L {ex:.2f} {ey:.2f}" stroke="{AZUL}" stroke-width="2.4" stroke-linecap="round" stroke-dasharray="1 5"/>'
        if lp > 0.98:
            s += f'<circle cx="{to[0]:.2f}" cy="{to[1]:.2f}" r="3.6" fill="{AZUL}"/>'
    pl, _ = pill(0, 0, label, size, fill, AZUL, 800, 2.5, (3, 4))
    s += grp(pl, x, y, sc)
    return s


def preco(cx, cy, rot, sc=1.0):
    """etiqueta de preço pendurada."""
    if sc <= 0: return ''
    w, h = 104, 44
    body = (f'<path d="M 0 -{h / 2} L {w - 14} -{h / 2} Q {w} -{h / 2} {w} -{h / 2 - 0} L {w} {h / 2} L 0 {h / 2} L -18 0 Z" '
            f'transform="translate(10 0)" fill="{AMARELO_C}" stroke="{NOITE}" stroke-width="3" stroke-linejoin="round"/>')
    body = (f'<path d="M -8 0 L 10 -22 L 108 -22 Q 114 -22 114 -16 L 114 16 Q 114 22 108 22 L 10 22 Z" transform="translate(4 5)" fill="{NOITE}"/>'
            f'<path d="M -8 0 L 10 -22 L 108 -22 Q 114 -22 114 -16 L 114 16 Q 114 22 108 22 L 10 22 Z" fill="{AMARELO_C}" stroke="{NOITE}" stroke-width="3" stroke-linejoin="round"/>'
            f'<circle cx="6" cy="0" r="4" fill="{BRANCO}" stroke="{NOITE}" stroke-width="2.5"/>')
    body += text(64, 7.5, 'R$ 1.499', 19, 800, NOITE, 'middle', -0.03)
    return f'<g transform="translate({cx:.2f} {cy:.2f}) rotate({rot:.2f}) scale({sc:.4f})">{body}</g>'


def palco(cx, cy, r, sc):
    if sc <= 0: return ''
    s = f'<circle cx="{cx + 8:.2f}" cy="{cy + 9:.2f}" r="{r}" fill="{NOITE}"/><circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r}" fill="{CREME}" stroke="{NOITE}" stroke-width="4"/>'
    return grp(s, 0, 0, sc, ox=cx, oy=cy)


def whip(t, a, b, dist=390):
    """deslocamento x da camada de uma cena: entra pela direita em a, sai pela esquerda em b."""
    pin = IO(seg(t, a - 0.22, 0.5))
    pout = IO(seg(t, b - 0.22, 0.5))
    return dist * (1 - pin) - dist * pout


def seta(cx, cy, h, op=1.0):
    d = f'M 0 {-h / 2} L {h * .42} {-h * .02} L {h * .16} {-h * .02} L {h * .16} {h / 2} L {-h * .16} {h / 2} L {-h * .16} {-h * .02} L {-h * .42} {-h * .02} Z'
    return (f'<g transform="translate({cx:.2f} {cy:.2f})" opacity="{op:.3f}"><path d="{d}" transform="translate(4 5)" fill="{NOITE}"/>'
            f'<path d="{d}" fill="{AMARELO_C}" stroke="{NOITE}" stroke-width="3" stroke-linejoin="round"/></g>')


# ------------------------------------------------------------------ cenas
def cena1(t, v):
    """gancho: título + tênis caro + a mola."""
    s = ''
    lines = [[('A', CREME), ('mola', AMARELO_C)],
             [('que', CREME), ('você', CREME), ('tem', CREME)],
             [('no', CREME), ('calcanhar', AMARELO_C)]]
    s += title(180, 92, lines, 32, v, -0.15, 0.08, lh=1.12)
    cx, cy, r = 180, 372, 128
    s += palco(cx, cy, r, B(seg(v, 0.05, 0.5)))
    # tênis
    pt = seg(v, 0.25, 0.55)
    mola_p = seg(v, 3.30, 1.0)
    if pt > 0:
        bob = math.sin(v * 3.2) * 2
        sc = 1.25 * B(pt)
        # quando a mola aparece o tênis desce um pouco
        dy = 34 * E(mola_p)
        inner = tenis_paths(4.2)
        # mola sai do calcanhar
        if mola_p > 0:
            ext = spring(mola_p, 1.6, 4.2)
            top_y = -8 - 78 * ext
            inner = coil(-26, top_y, -26, -4, n=5.5, amp=13, glow=cl(mola_p * 2) * (0.7 + 0.3 * math.sin(v * 8)), sw=5.2) + inner
        s += grp(inner, cx - 30 * 1.25 + 10, cy + 10 + bob + dy, sc, ox=0, oy=0)
    # preço
    pp = seg(v, 1.30, 0.6)
    if pp > 0:
        sw_ = math.exp(-2.2 * max(v - 1.3, 0)) * math.sin(max(v - 1.3, 0) * 9) * 14
        s += preco(cx + 22, cy - 72, -8 + sw_, B(pp))
    return s


def painel(x, y, w, h, inner, fill=BOX_AM):
    cid = f'pn{int(x)}{int(y)}'
    s = f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16"/></clipPath>'
    s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{fill}"/>'
    s += f'<g clip-path="url(#{cid})">{inner}</g>'
    s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="none" stroke="{AZUL}" stroke-width="2.5"/>'
    return s


CX, CY, CW, CH = 46, 208, 268, 306     # cartão padrão
PX, PY, PW, PH = 62, 258, 236, 190      # painel dentro do cartão
LEG_S = 0.70                            # escala da perna no painel
LEG_O = (PX + 156, PY + PH - 46)        # tornozelo no painel


def leg_at(t, ox=0, oy=0, ang=0, mola=None, calf=1.0):
    g, pts = perna(t, ang, mola, calf, 4.6)
    tx, ty = LEG_O[0] + ox, LEG_O[1] + oy
    ax, ay, hx, hy = pts
    conv = lambda x, y: (tx + x * LEG_S, ty + y * LEG_S)
    return f'<g transform="translate({tx:.2f} {ty:.2f}) scale({LEG_S})">{g}</g>', conv(ax, ay), conv(hx, hy), conv


def chao(y, op=1.0):
    return f'<path d="M {PX + 10} {y:.2f} L {PX + PW - 10} {y:.2f}" stroke="{AZUL}" stroke-width="3" stroke-linecap="round" opacity="{0.35 * op:.3f}"/>'


def cena2(t, v):
    """tendão de Aquiles: liga a panturrilha ao pé."""
    s = card(CX, CY, CW, CH, 'Tendão de Aquiles')
    gl = seg(v, 5.60, 0.35) * (0.75 + 0.25 * math.sin(v * 7))
    pulse = seg(v, 5.60, 0.6)
    mola = dict(glow=gl, amp=11 + 4 * math.exp(-5 * max(v - 5.7, 0)) * math.sin(max(v - 5.7, 0) * 18) * (v > 5.7))
    pe = 0
    if v > 9.30:
        q = v - 9.30
        pe = -math.exp(-4 * q) * math.sin(q * 14) * 6
    g, A, Hh, conv = leg_at(t, oy=pe, mola=mola)
    inner = chao(LEG_O[1] + 41 * LEG_S + 1) + g
    # anel no calcanhar
    pc = seg(v, 6.80, 0.9)
    if 0 < pc < 1:
        inner += f'<circle cx="{Hh[0]:.2f}" cy="{Hh[1]:.2f}" r="{6 + 26 * E(pc):.2f}" fill="none" stroke="{LARANJA_V}" stroke-width="{4 * (1 - pc) + 0.5:.2f}"/>'
    s += painel(PX, PY, PW, PH, inner)
    mid = ((A[0] + Hh[0]) / 2 - 7, (A[1] + Hh[1]) / 2)
    calf_pt = conv(-50, -150)
    s += tag(PX + 59, PY + 30, 'panturrilha', seg(v, 8.30, 0.5), to=calf_pt, size=13)
    s += tag(PX + 46, PY + 80, 'tendão', seg(v, 5.62, 0.5), to=mid, fill=AMARELO_C, size=13)
    s += tag(PX + 55, PY + 132, 'calcanhar', seg(v, 6.80, 0.5), to=(Hh[0] - 6, Hh[1] + 4), size=13)
    # rótulo abaixo
    s += text(180, CY + CH - 28, 'Liga a panturrilha ao pé.', 15, 600, AZUL, 'middle', -0.02, op=E(seg(v, 8.6, 0.4)))
    return s


def cena3(t, v):
    """guarda e devolve."""
    s = card(CX, CY, CW, CH, 'Guarda e devolve')
    # fases: queda até 10.80, estica 11.0-12.0, guarda 12.2-13.6, sai 14.0, devolve 14.6, empurra 16.1
    drop = E(seg(v, 10.15, 0.62))
    oy = -120 * (1 - drop)
    ang = 0.0
    st = IO(seg(v, 10.95, 0.75))          # dorsiflexão: calcanhar desce
    ang += 9 * st
    rel = seg(v, 14.45, 0.35)             # devolve: pé empurra
    ang = lerp(ang, -24, IO(rel))
    up = 0.0
    if v > 14.6:
        q = v - 14.6
        up = -46 * math.sin(min(q / 0.9, 1) * math.pi) if q < 0.9 else 0
        if v > 16.0:
            q2 = v - 16.0
            up += -70 * E(seg(q2, 0, 0.6))
            ang = lerp(ang, -24, 1)
    stored = seg(v, 12.1, 0.5) * (1 - seg(v, 14.55, 0.25))
    gl = stored * (0.7 + 0.3 * math.sin(v * 10))
    mola = dict(glow=gl, amp=11 + 3 * stored, n=6.5)
    g, A, Hh, conv = leg_at(t, oy=oy + up, ang=ang, mola=mola)
    inner = chao(LEG_O[1] + 41 * LEG_S + 1) + g
    # poeira na aterrissagem
    pd = seg(v, 10.72, 0.5)
    if 0 < pd < 1:
        gy = LEG_O[1] + 41 * LEG_S
        for sx in (-1, 1):
            inner += f'<circle cx="{LEG_O[0] + sx * (20 + 34 * E(pd)):.2f}" cy="{gy - 6:.2f}" r="{6 * (1 - pd) + 1:.2f}" fill="{AZUL}" opacity="{0.35 * (1 - pd):.3f}"/>'
            inner += f'<path d="M {LEG_O[0] + sx * (34 + 22 * E(pd)):.2f} {gy - 2:.2f} l {sx * 12:.2f} -10" stroke="{AZUL}" stroke-width="3" stroke-linecap="round" opacity="{1 - pd:.3f}"/>'
    # faíscas guardadas
    if stored > 0:
        for i in range(4):
            ph = v * 2.2 + i * 1.6
            fx = (A[0] + Hh[0]) / 2 - 20 + 12 * math.sin(ph * 1.3 + i)
            fy = A[1] + (Hh[1] - A[1]) * ((i + 0.5) / 4)
            inner += faisca(fx - 10, fy, 6 + 2 * math.sin(ph * 3), stored, ph * 30)
    # energia sendo devolvida: faíscas sobem
    pr = seg(v, 14.6, 1.0)
    if 0 < pr < 1:
        for i in range(5):
            fx = Hh[0] - 18 + i * 12
            fy = Hh[1] - 10 - 120 * E(pr) - i * 6
            inner += faisca(fx, fy, 6, 1 - pr, i * 40)
    s += painel(PX, PY, PW, PH, inner)
    # seta subindo
    pa = seg(v, 14.62, 0.45)
    if pa > 0:
        s += seta(PX + 54, PY + 92 - 10 * E(seg(v, 16.05, 0.5)), 64 * B(pa), cl(pa * 2))
    # chips
    p1, w1 = pill(0, 0, 'guarda', 15, AMARELO_C if v > 12.2 else BRANCO, AZUL, 800, 2.5, (3, 4))
    p2, w2 = pill(0, 0, 'devolve', 15, AMARELO_C if v > 14.6 else BRANCO, AZUL, 800, 2.5, (3, 4))
    cy_ = CY + CH - 33
    gap = 12
    x1 = 180 - (w1 + w2 + gap) / 2 + w1 / 2
    x2 = x1 + w1 / 2 + gap + w2 / 2
    s += grp(p1, x1, cy_, B(seg(v, 12.1, 0.45)) if v > 12.1 else 0)
    s += grp(p2, x2, cy_, B(seg(v, 14.5, 0.45)) if v > 14.5 else 0)
    return s


def cena4(t, v):
    """mola frouxa: mais impacto pra perna e o joelho."""
    s = card(CX, CY, CW, CH, 'Mola frouxa')
    # perna pulando sem mola: cai em 20.8
    drop = E(seg(v, 20.30, 0.48)) if v < 20.78 else 1
    oy = -60 * (1 - drop) if v > 19.9 else 0
    if 19.9 < v < 20.3:
        oy = -60 * E(seg(v, 19.9, 0.4))
    sag = 10 * seg(v, 18.3, 0.8)
    mola = dict(amp=15, n=4.2, sag=sag, wob=1.0 * seg(v, 18.3, 0.8), col='#F3E7B0', sw=4.0)
    shake = 0
    if v > 20.78:
        q = v - 20.78
        shake = math.exp(-5 * q) * math.sin(q * 40) * 3
    g, A, Hh, conv = leg_at(t, ox=shake, oy=oy, mola=mola, calf=0.86)
    inner = chao(LEG_O[1] + 41 * LEG_S + 1) + g
    # ondas de impacto subindo a perna
    pi_ = seg(v, 20.78, 1.6)
    if 0 < pi_ < 1:
        gy = LEG_O[1] + 41 * LEG_S
        for i in range(3):
            q = cl(pi_ * 1.25 - i * 0.12)
            if 0 < q < 1:
                yy = gy - 4 - q * 190
                op = (1 - q) * 0.95
                inner += (f'<path d="M {LEG_O[0] - 36:.2f} {yy + 6:.2f} Q {LEG_O[0] - 10:.2f} {yy - 10:.2f} {LEG_O[0] + 16:.2f} {yy + 6:.2f}" '
                          f'fill="none" stroke="{VERMELHO}" stroke-width="4.5" stroke-linecap="round" opacity="{op:.3f}"/>')
        pr = seg(v, 20.78, 0.5)
        if pr < 1:
            for sx in (-1, 1):
                for j in range(3):
                    a = math.radians(-90 + sx * (35 + j * 25))
                    r0, r1 = 26 + 10 * E(pr), 40 + 18 * E(pr)
                    cx_, cy_ = LEG_O[0] + 10, gy - 2
                    inner += (f'<path d="M {cx_ + r0 * math.cos(a):.2f} {cy_ + r0 * math.sin(a):.2f} L {cx_ + r1 * math.cos(a):.2f} {cy_ + r1 * math.sin(a):.2f}" '
                              f'stroke="{VERMELHO}" stroke-width="4" stroke-linecap="round" opacity="{1 - pr:.3f}"/>')
    s += painel(PX, PY, PW, PH, inner, BOX_RS)
    s += text(180, CY + CH - 37, 'Mais impacto pro', 15, 600, AZUL, 'middle', -0.02, op=E(seg(v, 20.9, 0.4)))
    s += text(180, CY + CH - 18, 'resto da perna.', 15, 600, AZUL, 'middle', -0.02, op=E(seg(v, 21.05, 0.4)))
    # selo ✕
    s += grp(badge(0, 0, False, 19, 3.5), CX + CW - 8, CY + 6, B(seg(v, 19.10, 0.45)))
    # Joelho com dor
    pj = seg(v, 22.80, 0.5)
    if pj > 0:
        jx, jy, jr = PX + 64, PY + 78, 50
        js = palco(jx, jy, jr, 1) + art('joelhoDor', jx - 44, jy - 50, 88, 90, t)
        s += grp(js, 0, 0, B(pj), ox=jx, oy=jy)
    return s


EXS = [('ex_panturrilha', 'Ponta dos pés', 24.15, 25.75), ('ex_panturrilha1', 'Numa perna só', 28.05, 28.45), ('ex_pontacalc', 'Ponta e calcanhar', 29.0, 29.35)]


def cena5(t, v):
    s = ''
    x, y, w = 46, 208, 268
    rowh, top = 58, 54
    h = top + 3 * rowh + 8
    s += card(x, y, w, h, 'Como firmar a mola')
    for i, (key, nome, t0, tk) in enumerate(EXS):
        p = seg(v, t0, 0.5)
        if p <= 0: continue
        ry = y + top + i * rowh
        rs = ''
        bx, bw = x + 18, 50
        rs += f'<rect x="{bx}" y="{ry}" width="{bw}" height="{bw}" rx="12" fill="{BOX_AM}" stroke="{AZUL}" stroke-width="2.5"/>'
        rs += art(key, bx + 3, ry + 3, bw - 6, bw - 6, t)
        rs += text(bx + bw + 12, ry + bw / 2 + 6, nome, 16, 800, AZUL, 'start', -0.035)
        rs += grp(badge(0, 0, True, 13, 2.8), x + w - 30, ry + bw / 2, B(seg(v, tk, 0.45)))
        s += grp(rs, 30 * (1 - E(p)), 0, 1, op=cl(p * 2))
    # dose
    base = y + h + 50
    pA = seg(v, 29.45, 0.4) * (1 - seg(v, 31.95, 0.22))
    if pA > 0:
        s += grp(title(180, base - 26, [[('Poucos', AMARELO_C), ('minutos,', AMARELO_C)],
                                       [('algumas', CREME), ('vezes', CREME)], [('por', CREME), ('semana.', CREME)]], 21, v, 29.45, 0.07, lh=1.2),
                 op=1 - seg(v, 31.95, 0.22))
    if v > 32.0:
        s += title(180, base - 26, [[('Aumentando', CREME)], [('aos', AMARELO_C), ('poucos.', AMARELO_C)]], 21, v, 32.02, 0.09, lh=1.2)
        # degraus
        pd = seg(v, 32.3, 0.6)
    return s


def phone(cx, top, w, frame_idx):
    sw_ = w / 540
    h = 1170 * sw_
    bz = 6
    f = f'/home/user/m5/forca/f_{frame_idx:04d}.png'
    cid = 'phc'
    s = f'<rect x="{cx - w / 2 - bz + 6:.2f}" y="{top - bz + 8:.2f}" width="{w + 2 * bz:.2f}" height="{h + 2 * bz:.2f}" rx="26" fill="{NOITE}" opacity=".55"/>'
    s += f'<rect x="{cx - w / 2 - bz:.2f}" y="{top - bz:.2f}" width="{w + 2 * bz:.2f}" height="{h + 2 * bz:.2f}" rx="26" fill="#10183A" stroke="{NOITE}" stroke-width="2"/>'
    s += f'<clipPath id="{cid}"><rect x="{cx - w / 2:.2f}" y="{top:.2f}" width="{w:.2f}" height="{h:.2f}" rx="20"/></clipPath>'
    s += f'<image href="{f}" x="{cx - w / 2:.2f}" y="{top:.2f}" width="{w:.2f}" height="{h:.2f}" clip-path="url(#{cid})"/>'
    s += f'<rect x="{cx - 22:.2f}" y="{top + 6:.2f}" width="44" height="12" rx="6" fill="#10183A"/>'
    return s


def cena6(t, v):
    s = ''
    pin = E(seg(v, 33.80, 0.7))
    pout = IO(seg(v, 38.15, 0.5))
    top = 214 + 420 * (1 - pin) + 470 * pout
    vt = cl(v - 33.65, 0, 9.2)
    fi = 1 + int(vt * 30)
    fi = min(fi, 279)
    s += phone(180, top, 172, fi)
    c1, _ = pill(0, 0, 'Fortalecimento', 16, AMARELO_C, NOITE, 800, 3, (4, 5))
    c2, _ = pill(0, 0, '40 s cada', 16, BRANCO, AZUL, 800, 3, (4, 5))
    s += grp(c1, 122, top + 74 - 4 * math.sin(v * 2), B(seg(v, 35.05, 0.45)), rot=-5)
    s += grp(c2, 262, top + 170 + 4 * math.sin(v * 2 + 1), B(seg(v, 36.52, 0.45)), rot=4)
    return s


def cena7(t, v):
    s = ''
    lines = [[('Antes', CREME), ('do', CREME)], [('próximo', CREME), ('tênis,', CREME)],
             [('cuida', AMARELO_C), ('da', AMARELO_C)], [('sua', AMARELO_C), ('mola.', AMARELO_C)]]
    tl = title(180, 84, lines, 30, v, 38.35, 0.08, lh=1.1)
    s += tl
    cx, cy, r = 180, 384, 124
    s += palco(cx, cy, r, B(seg(v, 38.45, 0.5)))
    pt = seg(v, 38.6, 0.5)
    mola_p = seg(v, 39.45, 1.0)
    if pt > 0:
        bob = math.sin(v * 3.2) * 2
        inner = tenis_paths(4.2)
        if mola_p > 0:
            ext = spring(mola_p, 1.6, 4.2)
            inner = coil(-26, -8 - 78 * ext, -26, -4, n=5.5, amp=13, glow=cl(mola_p * 2) * (0.7 + 0.3 * math.sin(v * 8)), sw=5.2) + inner
        s += grp(inner, cx - 27.5, cy + 10 + bob + 34 * E(mola_p), 1.25 * B(pt))
    return s


def fecho(t, v):
    s = ''
    t0 = FECHO - 0.25
    s += logo(180, 84, 38, t=v, t0=t0)
    s += title(180, 240, [[('O', CREME), ('fortalecimento', CREME)], [('já', AMARELO_C), ('vem', AMARELO_C), ('no', AMARELO_C), ('app.', AMARELO_C)]], 22, v, t0 + 0.55, 0.07, lh=1.2)
    s += title(180, 314, [[('E', CREME), ('você?', CREME)]], 20, v, t0 + 1.35, 0.08)
    o1, _ = pill(0, 0, 'Comprei tênis caro', 15, BRANCO, AZUL, 700, 2.5, (3, 4), padx=18, h=34)
    o2, _ = pill(0, 0, 'Corro com qualquer um', 15, BRANCO, AZUL, 700, 2.5, (3, 4), padx=18, h=34)
    s += grp(o1, 180, 364, B(seg(v, t0 + 1.6, 0.45)))
    s += grp(o2, 180, 408, B(seg(v, t0 + 1.78, 0.45)))
    lw = tw('Começar hoje', 20, 800, -0.02)
    aw = 18
    bw_ = lw + 10 + aw + 60
    bt = rrect(-bw_ / 2, -25, bw_, 50, 25, LARANJA, NOITE, 3, (5, 6))
    x0 = -bw_ / 2 + 30
    bt += text(x0, 7.2, 'Começar hoje', 20, 800, '#FFFFFF', 'start', -0.02)
    ax_ = x0 + lw + 10
    bt += (f'<path d="M {ax_:.2f} 0 L {ax_ + aw:.2f} 0 M {ax_ + aw - 6:.2f} -6 L {ax_ + aw:.2f} 0 L {ax_ + aw - 6:.2f} 6" '
           f'fill="none" stroke="#FFFFFF" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>')
    tb = CTA_V + 2.35
    pb = seg(v, tb, 0.5)
    pulse = 1 + 0.035 * max(0, math.sin((v - tb - 0.6) * 4.2)) if v > tb + 0.6 else 1
    s += grp(bt, 180, 476, B(pb) * pulse)
    return s


FUN = {'s1': cena1, 's2': cena2, 's3': cena3, 's4': cena4, 's5': cena5, 's6': cena6, 's7': cena7, 'fecho': fecho}


def mini(kind, op=1.0, dy=0.0):
    if op <= 0: return ''
    g = logo(180, 96 + dy, 23, NOITE if kind == 'L' else AMARELO_C, sw=2)
    return f'<g opacity="{op:.3f}">{g}</g>'


def mini_state(v):
    """opacidade e deslocamento do logo pequeno (cenas 2 a 6)."""
    pin = seg(v, 4.75, 0.45)
    pout = seg(v, 38.05, 0.35)
    return cl(pin * 1.5) * (1 - pout), (1 - E(pin)) * -14 - 14 * E(pout)


def frame(t):
    v = k(t)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="1080" height="1920">', DEFS]
    # fundo: último fundo diferente + wipe circular
    cur = 0
    for i, c in enumerate(CENAS):
        if v >= c[1] - 0.15: cur = i
    kind = CENAS[cur][3]
    prev = CENAS[cur - 1][3] if cur > 0 else kind
    mop, mdy = mini_state(v)
    out.append(bg(prev))
    out.append(mini(prev, mop, mdy))
    if prev != kind:
        p = E(seg(v, CENAS[cur][1] - 0.15, 0.6))
        r = 430 * p
        out.append(f'<clipPath id="wp"><circle cx="{WIPE_C[0]}" cy="{WIPE_C[1]}" r="{r:.2f}"/></clipPath>')
        out.append(f'<g clip-path="url(#wp)">{bg(kind)}{mini(kind, mop, mdy)}</g>')
    # conteúdo
    for i, (nome, a, b, _) in enumerate(CENAS):
        if v < a - 0.3 or v > b + 0.35: continue
        if nome in ('s2', 's3', 's4', 's5'):
            dx = whip(v, a, b)
            if abs(dx) > 400: continue
            out.append(grp(FUN[nome](t, v), dx, 0))
        elif nome == 's1':
            dx = whip(v, -5, b)
            pt = seg(v, b - 0.25, 0.35)
            out.append(grp(FUN[nome](t, v), dx, 0, op=1 - pt * 0.0))
        elif nome == 's6':
            out.append(FUN[nome](t, v))
        elif nome == 's7':
            pout = IO(seg(v, b - 0.53, 0.30))
            out.append(grp(FUN[nome](t, v), 0, 40 * pout, op=1 - pout))
        else:
            out.append(FUN[nome](t, v))
    out.append('</svg>')
    return ''.join(out)


if __name__ == '__main__':
    import resvg_py
    tt = [float(x) for x in sys.argv[1:]]
    for x in tt:
        png = resvg_py.svg_to_bytes(svg_string=frame(x), font_dirs=['/home/user/fonts'], skip_system_fonts=True, resources_dir='/')
        open(f'/home/user/m5/q_{x:06.2f}.png', 'wb').write(bytes(png))
