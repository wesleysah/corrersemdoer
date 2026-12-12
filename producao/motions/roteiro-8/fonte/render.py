"""Roteiro 8 - Correr devagar te deixa mais rápido. Cada quadro é função pura do tempo t."""
import sys, math
sys.path.insert(0, '/home/user/m8/tools')
from lib import *

OFF = 0.25          # narração começa em t = OFF
FECHO = 40.45       # tempo de voz em que entra o fecho
CTA_V = 40.64       # 'Salva esse vídeo e corre mais leve amanhã.' (na mesma narração)
CTA2 = 43.55        # CTA do app (arquivo separado)
DUR = OFF + 50.2

CENAS = [('s1', -1.0, 6.80, 'A'), ('s2', 6.80, 15.20, 'L'), ('s3', 15.20, 23.30, 'A'),
         ('s4', 23.30, 30.45, 'L'), ('s5', 30.45, 37.85, 'A'), ('s6', 37.85, FECHO, 'A'),
         ('fecho', FECHO, 99, 'A')]
WIPE_C = (180, 352)


def k(t):
    return t - OFF


# ------------------------------------------------------------------ peças (padrão do roteiro 5)
def card(x, y, w, h, titulo, size=21, sw=3):
    s = rrect(x, y, w, h, 22, BRANCO, NOITE, sw, (6, 7))
    s += text(x + w / 2, y + 36, titulo, size, 800, AZUL, 'middle', -0.04)
    return s


def tag(x, y, label, p, to=None, fill=BRANCO, size=13):
    if p <= 0: return ''
    s = ''
    if to is not None:
        lp = E(seg(p, 0.25, 0.75))
        ex, ey = lerp(x, to[0], lp), lerp(y, to[1], lp)
        s += f'<path d="M {x:.2f} {y:.2f} L {ex:.2f} {ey:.2f}" stroke="{AZUL}" stroke-width="2.4" stroke-linecap="round" stroke-dasharray="1 5"/>'
        if lp > 0.98:
            s += f'<circle cx="{to[0]:.2f}" cy="{to[1]:.2f}" r="3.6" fill="{AZUL}"/>'
    pl, _ = pill(0, 0, label, size, fill, AZUL, 800, 2.5, (3, 4))
    s += grp(pl, x, y, B(p))
    return s


def palco(cx, cy, r, sc):
    if sc <= 0: return ''
    s = f'<circle cx="{cx + 8:.2f}" cy="{cy + 9:.2f}" r="{r}" fill="{NOITE}"/><circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r}" fill="{CREME}" stroke="{NOITE}" stroke-width="4"/>'
    return grp(s, 0, 0, sc, ox=cx, oy=cy)


def painel(x, y, w, h, inner, fill=BOX_AM):
    cid = f'pn{int(x)}{int(y)}'
    s = f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16"/></clipPath>'
    s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{fill}"/>'
    s += f'<g clip-path="url(#{cid})">{inner}</g>'
    s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="none" stroke="{AZUL}" stroke-width="2.5"/>'
    return s


def whip(t, a, b, dist=390):
    pin = IO(seg(t, a - 0.22, 0.5))
    pout = IO(seg(t, b - 0.22, 0.5))
    return dist * (1 - pin) - dist * pout


def seta_h(x0, x1, y, p, col=AZUL, sw=4):
    """seta horizontal desenhada como traço (Sora não tem a seta)."""
    if p <= 0: return ''
    xe = lerp(x0, x1, E(p))
    s = f'<path d="M {x0:.2f} {y:.2f} L {xe:.2f} {y:.2f}" stroke="{col}" stroke-width="{sw}" stroke-linecap="round"/>'
    if p > 0.35:
        a = cl((p - 0.35) / 0.4)
        s += (f'<path d="M {xe - 9 * a:.2f} {y - 9 * a:.2f} L {xe:.2f} {y:.2f} L {xe - 9 * a:.2f} {y + 9 * a:.2f}" fill="none" '
              f'stroke="{col}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>')
    return s


def linha_txt(y, s, v, t0, size=15, color=AZUL):
    return text(180, y, s, size, 600, color, 'middle', -0.02, op=E(seg(v, t0, 0.4)))


CX, CY, CW, CH = 46, 208, 268, 306     # cartão padrão
PX, PY, PW, PH = 62, 258, 236, 190      # painel dentro do cartão


# ------------------------------------------------------------------ cena 1: gancho
def cena1(t, v):
    s = ''
    lines = [[('Correr', CREME), ('devagar', AMARELO_C)],
             [('te', CREME), ('deixa', CREME)],
             [('mais', AMARELO_C), ('rápido', AMARELO_C)]]
    s += title(180, 92, lines, 32, v, -0.15, 0.08, lh=1.12)
    cx, cy, r = 180, 374, 126
    s += palco(cx, cy, r, B(seg(v, 0.05, 0.5)))
    # chão
    if v > 0.3:
        s += f'<path d="M {cx - 96} 438 L {cx + 96} 438" stroke="{AZUL}" stroke-width="3" stroke-linecap="round" opacity="{0.25 * cl((v - 0.3) * 3):.3f}"/>'
    # interrogação enquanto fala 'parece contraditório'
    pq = seg(v, 0.45, 0.45); pqo = IO(seg(v, 2.75, 0.3))
    if pq > 0 and pqo < 1:
        s += grp(text(0, 26, '?', 84, 800, AZUL, 'middle', 0), cx, cy - 6, B(pq) * (1 - pqo), rot=8 * math.sin(v * 3))
    # direita: o objetivo (mais rápido) aparece em 'rápido'
    pr = seg(v, 3.00, 0.5)
    if pr > 0:
        g = art('forca', 0, 0, 92, 112, t)
        s += grp(g, 228 - 46, 438 - 112, B(pr), ox=46, oy=112)
        pl, _ = pill(0, 0, 'rápido', 14, AMARELO_C, NOITE, 800, 2.5, (3, 4))
        s += grp(pl, 228, 460, B(seg(v, 3.20, 0.45)))
    # esquerda: o caminho (devagar) aparece em 'DEVAGAR'
    pd = seg(v, 5.50, 0.5)
    if pd > 0:
        g = art('anda', 0, 0, 92, 112, t)
        s += grp(g, 130 - 46, 438 - 112, B(pd), ox=46, oy=112)
        pl, _ = pill(0, 0, 'devagar', 14, BRANCO, AZUL, 800, 2.5, (3, 4))
        s += grp(pl, 130, 460, B(seg(v, 5.62, 0.45)))
    s += seta_h(164, 194, 372, seg(v, 5.85, 0.45), AZUL, 4)
    return s


# ------------------------------------------------------------------ cena 2: o motor
def coracao(cx, cy, sc, glow=0.0):
    d = ('M 0 18 C -6 12 -30 -2 -30 -16 C -30 -28 -20 -34 -12 -34 C -5 -34 -1 -29 0 -25 '
         'C 1 -29 5 -34 12 -34 C 20 -34 30 -28 30 -16 C 30 -2 6 12 0 18 Z')
    s = ''
    if glow > 0:
        s += f'<path d="{d}" fill="{AMARELO_C}" opacity="{0.5 * glow:.3f}" transform="scale(1.32) translate(0 2)"/>'
    s += f'<path d="{d}" transform="translate(3 4)" fill="{NOITE}"/>'
    s += f'<path d="{d}" fill="{VERMELHO}" stroke="{NOITE}" stroke-width="3" stroke-linejoin="round"/>'
    s += f'<path d="M -19 -22 C -16 -27 -11 -27 -8 -25" fill="none" stroke="{BRANCO}" stroke-width="3.4" stroke-linecap="round" opacity=".85"/>'
    return f'<g transform="translate({cx:.2f} {cy:.2f}) scale({sc:.4f})">{s}</g>'


def musculo(cx, cy, sc, glow=0.0):
    d = 'M -34 0 C -24 -22 24 -22 34 0 C 24 22 -24 22 -34 0 Z'
    s = ''
    if glow > 0:
        s += f'<path d="{d}" fill="{AMARELO_C}" opacity="{0.5 * glow:.3f}" transform="scale(1.28)"/>'
    s += f'<path d="{d}" transform="translate(3 4)" fill="{NOITE}"/>'
    s += f'<path d="{d}" fill="{PELE}" stroke="{NOITE}" stroke-width="3" stroke-linejoin="round"/>'
    for yy in (-7, 0, 7):
        s += f'<path d="M -20 {yy} C -8 {yy - 3} 8 {yy - 3} 20 {yy}" fill="none" stroke="#D99A6E" stroke-width="2.6" stroke-linecap="round"/>'
    # tendões nas pontas
    s += f'<path d="M -34 0 L -44 0 M 34 0 L 44 0" stroke="{NOITE}" stroke-width="3" stroke-linecap="round"/>'
    return f'<g transform="translate({cx:.2f} {cy:.2f}) scale({sc:.4f})">{s}</g>'


def vaso_pt(s):
    """ponto no vaso (curva cúbica do coração ao músculo), s 0..1."""
    p0, p1, p2, p3 = (124, 372), (160, 330), (196, 414), (232, 372)
    u = 1 - s
    x = u ** 3 * p0[0] + 3 * u * u * s * p1[0] + 3 * u * s * s * p2[0] + s ** 3 * p3[0]
    y = u ** 3 * p0[1] + 3 * u * u * s * p1[1] + 3 * u * s * s * p2[1] + s ** 3 * p3[1]
    return x, y


def cena2(t, v):
    s = card(CX, CY, CW, CH, 'O motor')
    inner = ''
    # vaso
    pv = seg(v, 10.75, 0.6)
    if pv > 0:
        n = 40
        pts = [vaso_pt(i / n * E(pv)) for i in range(n + 1)]
        d = 'M ' + ' L '.join(f'{x:.2f} {y:.2f}' for x, y in pts)
        inner += f'<path d="{d}" fill="none" stroke="{NOITE}" stroke-width="13" stroke-linecap="round"/>'
        inner += f'<path d="{d}" fill="none" stroke="{LARANJA_V}" stroke-width="7" stroke-linecap="round"/>'
        # oxigênio correndo
        if pv >= 1:
            for i in range(5):
                q = ((v - 11.2) * 0.45 + i / 5) % 1
                x, y = vaso_pt(q)
                op = cl(min(q, 1 - q) * 8)
                inner += f'<circle cx="{x:.2f}" cy="{y:.2f}" r="4.2" fill="{BRANCO}" stroke="{AZUL}" stroke-width="1.8" opacity="{op:.3f}"/>'
    # coração batendo (mais forte depois de 'eficiente')
    ph = seg(v, 7.10, 0.5)
    if ph > 0:
        beat = 0.0
        if v > 7.6:
            q = (v * 1.25) % 1
            amp = 0.06 if v < 9.2 else 0.11
            beat = amp * math.exp(-q * 9) + amp * 0.6 * math.exp(-max(q - 0.18, 0) * 9) * (q > 0.18)
        inner += coracao(118, 372, 1.05 * B(ph) + beat, glow=seg(v, 9.2, 0.5) * (1 - seg(v, 10.6, 0.4)))
    # músculo
    pm = seg(v, 12.80, 0.5)
    if pm > 0:
        inner += musculo(238, 372, 0.95 * B(pm), glow=seg(v, 13.6, 0.5) * (0.7 + 0.3 * math.sin(v * 6)))
    s += painel(PX, PY, PW, PH, inner)
    s += tag(118, PY + 30, 'coração', seg(v, 9.20, 0.5), to=(118, 340))
    s += tag(180, PY + PH - 26, 'vasos', seg(v, 10.80, 0.5), to=(180, 396), fill=AMARELO_C)
    s += tag(238, PY + 30, 'músculo', seg(v, 12.84, 0.5), to=(238, 352))
    s += linha_txt(CY + CH - 26, 'Mais oxigênio no músculo.', v, 13.6)
    return s


# ------------------------------------------------------------------ cena 3: 80 / 20
def fatia(cx, cy, r, a0, a1, fill):
    if a1 - a0 < 0.2: return ''
    a0r, a1r = math.radians(a0 - 90), math.radians(a1 - 90)
    x0, y0 = cx + r * math.cos(a0r), cy + r * math.sin(a0r)
    x1, y1 = cx + r * math.cos(a1r), cy + r * math.sin(a1r)
    large = 1 if a1 - a0 > 180 else 0
    if a1 - a0 >= 359.9:
        return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"/>'
    return f'<path d="M {cx} {cy} L {x0:.2f} {y0:.2f} A {r} {r} 0 {large} 1 {x1:.2f} {y1:.2f} Z" fill="{fill}"/>'


def cena3(t, v):
    s = card(CX, CY, CW, CH, 'Os atletas fazem')
    cx, cy, r = 180, 352, 70
    inner = ''
    pc = seg(v, 15.55, 0.5)
    if pc > 0:
        pie = f'<circle cx="{cx + 5}" cy="{cy + 6}" r="{r}" fill="{NOITE}"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="{BRANCO}"/>'
        p80 = IO(seg(v, 18.60, 0.9))
        p20 = IO(seg(v, 21.45, 0.6))
        pie += fatia(cx, cy, r, 0, 288 * p80, AMARELO_C)
        pie += fatia(cx, cy, r, 288, 288 + 72 * p20, LARANJA)
        if p80 > 0.02:
            a = math.radians(-90)
            pie += f'<path d="M {cx} {cy} L {cx:.2f} {cy - r:.2f}" stroke="{NOITE}" stroke-width="3"/>'
            a2 = math.radians(288 * p80 - 90)
            pie += f'<path d="M {cx} {cy} L {cx + r * math.cos(a2):.2f} {cy + r * math.sin(a2):.2f}" stroke="{NOITE}" stroke-width="3"/>'
        pie += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{NOITE}" stroke-width="3.5"/>'
        # números dentro das fatias
        pie += text(cx - 12, cy + 26, '80%', 22, 800, AZUL, 'middle', -0.04, op=E(seg(v, 19.1, 0.4)))
        a3 = math.radians(324 - 90)
        pie += text(cx + 0.62 * r * math.cos(a3), cy + 0.62 * r * math.sin(a3) + 5, '20%', 13, 800, '#FFFFFF', 'middle', -0.03, op=E(seg(v, 21.9, 0.35)))
        inner += grp(pie, 0, 0, B(pc), ox=cx, oy=cy)
    s += painel(PX, PY, PW, PH, inner)
    # legenda em pílulas
    p1, w1 = pill(0, 0, '80% leve', 15, AMARELO_C, AZUL, 800, 2.5, (3, 4))
    p2, w2 = pill(0, 0, '20% forte', 15, LARANJA, '#FFFFFF', 800, 2.5, (3, 4))
    gap = 12
    x1 = 180 - (w1 + w2 + gap) / 2 + w1 / 2
    x2 = x1 + w1 / 2 + gap + w2 / 2
    cy_ = CY + CH - 33
    s += grp(p1, x1, cy_, B(seg(v, 20.30, 0.45)))
    s += grp(p2, x2, cy_, B(seg(v, 21.95, 0.45)))
    return s


# ------------------------------------------------------------------ cena 4: escala 0 a 10
def cena4(t, v):
    s = card(CX, CY, CW, CH, 'Quanto é leve?')
    inner = ''
    bx0, bx1, by, bh = 86, 274, 304, 18
    step = (bx1 - bx0) / 10
    ps = seg(v, 23.60, 0.5)
    if ps > 0:
        sc_ = ''
        sc_ += f'<rect x="{bx0 + 3}" y="{by + 4}" width="{bx1 - bx0}" height="{bh}" rx="9" fill="{NOITE}"/>'
        sc_ += f'<rect x="{bx0}" y="{by}" width="{bx1 - bx0}" height="{bh}" rx="9" fill="{BRANCO}"/>'
        # preenchimento até 4 (leve)
        pf = E(seg(v, 24.75, 0.75))
        if pf > 0:
            sc_ += f'<rect x="{bx0}" y="{by}" width="{4 * step * pf:.2f}" height="{bh}" rx="9" fill="{VERDE}"/>'
            if pf > 0.6:
                sc_ += f'<rect x="{bx0 + 9}" y="{by}" width="{max(4 * step * pf - 9, 0):.2f}" height="{bh}" fill="{VERDE}"/>'
        sc_ += f'<rect x="{bx0}" y="{by}" width="{bx1 - bx0}" height="{bh}" rx="9" fill="none" stroke="{NOITE}" stroke-width="2.6"/>'
        for i in range(11):
            x = bx0 + i * step
            if 0 < i < 10:
                sc_ += f'<path d="M {x:.2f} {by + 4} L {x:.2f} {by + bh - 4}" stroke="{NOITE}" stroke-width="1.6" opacity=".35"/>'
            hi = i in (3, 4) and v > 24.8 + (0.56 if i == 4 else 0)
            sc_ += text(x, by + bh + 17, str(i), 12, 800, AZUL if not hi else NOITE, 'middle', -0.02, op=1 if hi or v < 24.8 else 0.55)
        # destaque 3 e 4
        ph = seg(v, 25.40, 0.45)
        if ph > 0:
            x3, x4 = bx0 + 3 * step, bx0 + 4 * step
            sc_ += f'<rect x="{x3 - 9:.2f}" y="{by + bh + 3}" width="{x4 - x3 + 18:.2f}" height="21" rx="10.5" fill="none" stroke="{VERDE}" stroke-width="2.6" opacity="{ph:.3f}"/>'
        inner += grp(sc_, 0, 18 * (1 - E(ps)), op=cl(ps * 2))
    # corredor leve, sorrindo
    pr = seg(v, 27.60, 0.5)
    if pr > 0:
        g = art('corre', 0, 0, 90, 98, t)
        inner += grp(g, 180 - 45 - 22, PY + PH - 106, B(pr), ox=45, oy=98)
    s += painel(PX, PY, PW, PH, inner)
    # 'leve' sobre a faixa 3-4
    pl, _ = pill(0, 0, 'leve', 13, AMARELO_C, AZUL, 800, 2.5, (3, 4))
    s += grp(pl, 86 + 3.5 * 18.8, 285, B(seg(v, 25.45, 0.45)))
    # balão do corredor
    pb = seg(v, 28.40, 0.45)
    if pb > 0:
        bl, _ = pill(0, 0, 'quero mais!', 13, BRANCO, AZUL, 800, 2.5, (3, 4))
        s += grp(bl, 226, 368, B(pb), rot=-3)
    s += linha_txt(CY + CH - 37, 'Termina querendo mais,', v, 27.75)
    s += linha_txt(CY + CH - 18, 'não acabado.', v, 29.45)
    return s


# ------------------------------------------------------------------ cena 5: o erro comum
def cena5(t, v):
    s = card(CX, CY, CW, CH, 'O erro comum')
    inner = ''
    rows = [('Treino 1', 31.95), ('Treino 2', 32.40), ('Treino 3', 32.85)]
    bx0, bx1 = 84, 248
    cansa = seg(v, 34.08, 0.6)
    for i, (lab, t0) in enumerate(rows):
        y = 290 + i * 50
        p = seg(v, t0 - 0.35, 0.4)
        if p <= 0: continue
        r = ''
        r += text(bx0, y - 7, lab, 12, 800, AZUL, 'start', -0.02)
        r += f'<rect x="{bx0 + 3}" y="{y + 3}" width="{bx1 - bx0}" height="16" rx="8" fill="{NOITE}"/>'
        r += f'<rect x="{bx0}" y="{y}" width="{bx1 - bx0}" height="16" rx="8" fill="{BRANCO}"/>'
        pf = E(seg(v, t0, 0.45))
        if pf > 0:
            col = LARANJA if cansa < 0.5 else VERMELHO
            r += f'<rect x="{bx0}" y="{y}" width="{max((bx1 - bx0) * pf, 16):.2f}" height="16" rx="8" fill="{col}"/>'
        r += f'<rect x="{bx0}" y="{y}" width="{bx1 - bx0}" height="16" rx="8" fill="none" stroke="{NOITE}" stroke-width="2.5"/>'
        r += text(bx1 + 22, y + 13, '10', 13, 800, NOITE, 'middle', -0.03, op=E(seg(v, t0 + 0.35, 0.3)))
        # tremor de cansaço
        sh = math.sin(v * 38 + i) * 1.4 * cansa * (1 - seg(v, 36.2, 0.6))
        r = grp(r, sh, 0)
        inner += grp(r, 22 * (1 - E(p)), 0, op=cl(p * 2))
    s += painel(PX, PY, PW, PH, inner, BOX_RS)
    s += grp(badge(0, 0, False, 19, 3.5), CX + CW - 8, CY + 6, B(seg(v, 33.20, 0.45)))
    s += linha_txt(CY + CH - 37, 'Cansa, não recupera', v, 34.10)
    s += text(180, CY + CH - 18, 'e a evolução trava.', 15, 600, AZUL, 'middle', -0.02, op=E(seg(v, 37.05, 0.35)))
    return s


# ------------------------------------------------------------------ cena 6: frase de fechamento
def cena6(t, v):
    s = ''
    lines = [[('Devagar', AMARELO_C), ('hoje,', AMARELO_C)],
             [('mais', CREME), ('longe', CREME)],
             [('amanhã.', CREME)]]
    s += title(180, 92, lines, 32, v, 37.95, 0.09, lh=1.12)
    cx, cy, r = 180, 380, 118
    s += palco(cx, cy, r, B(seg(v, 38.05, 0.5)))
    pr = seg(v, 38.20, 0.5)
    if pr > 0:
        # chão andando
        gy = 446
        lines_ = ''
        for i in range(6):
            x = 96 + ((i * 36 - (v - 38) * 70) % 216)
            op = cl(min(x - 96, 312 - x) / 30)
            lines_ += f'<path d="M {x:.2f} {gy} l 16 0" stroke="{AZUL}" stroke-width="3" stroke-linecap="round" opacity="{0.35 * op:.3f}"/>'
        s += f'<g opacity="{cl(pr * 2):.3f}">{lines_}</g>'
        g = art('corre', 0, 0, 108, 118, t)
        s += grp(g, cx - 54, gy - 118, B(pr), ox=54, oy=118)
    return s


# ------------------------------------------------------------------ fecho (sem botão)
def salvar_icone(cx, cy, sc):
    if sc <= 0: return ''
    d = 'M -11 -15 L 11 -15 Q 14 -15 14 -12 L 14 16 L 0 6 L -14 16 L -14 -12 Q -14 -15 -11 -15 Z'
    s = f'<circle cx="3" cy="4" r="30" fill="{NOITE}"/><circle cx="0" cy="0" r="30" fill="{CREME}" stroke="{NOITE}" stroke-width="3"/>'
    s += f'<path d="{d}" fill="{AMARELO_C}" stroke="{NOITE}" stroke-width="3" stroke-linejoin="round"/>'
    return f'<g transform="translate({cx:.2f} {cy:.2f}) scale({sc:.4f})">{s}</g>'


def plano_icone(cx, cy, sc, v, t0):
    """cartão do plano: cabeçalho laranja e 3 linhas que ganham check."""
    if sc <= 0.001: return ''
    w_, h_ = 112, 104
    x, y = -w_ / 2, -h_ / 2
    s = rrect(x, y, w_, h_, 16, CREME, NOITE, 3, (5, 6))
    s += f'<path d="M {x + 1.5:.2f} {y + 26:.2f} V {y + 16:.2f} a 14.5 14.5 0 0 1 14.5 -14.5 H {x + w_ - 16:.2f} a 14.5 14.5 0 0 1 14.5 14.5 V {y + 26:.2f} Z" fill="{LARANJA}"/>'
    s += f'<line x1="{x:.2f}" y1="{y + 26:.2f}" x2="{x + w_:.2f}" y2="{y + 26:.2f}" stroke="{NOITE}" stroke-width="3"/>'
    for i in range(3):
        ry = y + 44 + i * 22
        p = seg(v, t0 + i * 0.52, 0.35)
        s += f'<rect x="{x + 40:.2f}" y="{ry - 4:.2f}" width="{52 - 14 * (i % 2):.2f}" height="8" rx="4" fill="{AZUL}" opacity="0.35"/>'
        s += f'<circle cx="{x + 24:.2f}" cy="{ry:.2f}" r="8" fill="{BRANCO}" stroke="{NOITE}" stroke-width="2.5"/>'
        if p > 0:
            s += grp(badge(0, 0, True, r=8, sw=2.5), x + 24, ry, B(p))
    return grp(s, cx, cy, sc)


def fecho(t, v):
    s = ''
    t0 = FECHO - 0.10
    s += logo(180, 84, 38, t=v, t0=t0)
    # fase A: salvar o vídeo
    pa = IO(seg(v, CTA2 - 0.30, 0.35))
    if pa < 1:
        a_ = title(180, 240, [[('Salva', CREME), ('e', CREME), ('corre', CREME)],
                              [('mais', AMARELO_C), ('leve', AMARELO_C), ('amanhã.', AMARELO_C)]], 22, v, CTA_V + 0.05, 0.12, lh=1.2)
        ps = seg(v, CTA_V + 0.15, 0.45)
        bounce = 1 + 0.05 * math.exp(-3 * max(v - CTA_V - 0.8, 0)) * math.sin(max(v - CTA_V - 0.8, 0) * 12) if v > CTA_V + 0.8 else 1
        a_ += salvar_icone(180, 372, B(ps) * bounce)
        s += grp(a_, 0, -26 * pa, op=1 - pa)
    # fase B: CTA do app
    if v >= CTA2 - 0.05:
        s += title(180, 228, [[('O', CREME), ('app', CREME), ('monta', CREME)],
                              [('seu', CREME), ('plano', CREME)],
                              [('no', AMARELO_C), ('ritmo', AMARELO_C), ('certo.', AMARELO_C)]], 22, v, CTA2 + 0.05, 0.11, lh=1.2)
        s += plano_icone(180, 372, B(seg(v, CTA2 + 1.40, 0.45)), v, CTA2 + 2.05)
        lw = tw('Começar hoje', 20, 800, -0.02)
        aw = 18
        bw_ = lw + 10 + aw + 60
        bt = rrect(-bw_ / 2, -25, bw_, 50, 25, LARANJA, NOITE, 3, (5, 6))
        x0 = -bw_ / 2 + 30
        bt += text(x0, 7.2, 'Começar hoje', 20, 800, '#FFFFFF', 'start', -0.02)
        ax_ = x0 + lw + 10
        bt += (f'<path d="M {ax_:.2f} 0 L {ax_ + aw:.2f} 0 M {ax_ + aw - 6:.2f} -6 L {ax_ + aw:.2f} 0 L {ax_ + aw - 6:.2f} 6" '
               f'fill="none" stroke="#FFFFFF" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>')
        tb = CTA2 + 3.95
        pb = seg(v, tb, 0.5)
        pulse = 1 + 0.035 * max(0, math.sin((v - tb - 0.6) * 4.2)) if v > tb + 0.6 else 1
        s += grp(bt, 180, 476, B(pb) * pulse)
        hp, _ = pill(0, 0, '@corrersemdoer', 15, BRANCO, AZUL, 800, 2.5, (3, 4), padx=18, h=34)
        s += grp(hp, 180, 540, B(seg(v, CTA2 + 4.55, 0.45)))
    return s


FUN = {'s1': cena1, 's2': cena2, 's3': cena3, 's4': cena4, 's5': cena5, 's6': cena6, 'fecho': fecho}


def mini(kind, op=1.0, dy=0.0):
    if op <= 0: return ''
    g = logo(180, 96 + dy, 23, NOITE if kind == 'L' else AMARELO_C, sw=2)
    return f'<g opacity="{op:.3f}">{g}</g>'


def mini_state(v):
    pin = seg(v, 6.65, 0.45)
    pout = seg(v, 37.62, 0.35)
    return cl(pin * 1.5) * (1 - pout), (1 - E(pin)) * -14 - 14 * E(pout)


def frame(t):
    v = k(t)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="1080" height="1920">', DEFS]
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
        out.append(f'<clipPath id="wp"><circle cx="{WIPE_C[0]}" cy="{WIPE_C[1]}" r="{430 * p:.2f}"/></clipPath>')
        out.append(f'<g clip-path="url(#wp)">{bg(kind)}{mini(kind, mop, mdy)}</g>')
    for nome, a, b, _ in CENAS:
        if v < a - 0.3 or v > b + 0.35: continue
        if nome in ('s2', 's3', 's4', 's5'):
            dx = whip(v, a, b)
            if abs(dx) > 400: continue
            out.append(grp(FUN[nome](t, v), dx, 0))
        elif nome == 's1':
            out.append(grp(FUN[nome](t, v), whip(v, -5, b), 0))
        elif nome == 's6':
            pout = IO(seg(v, b - 0.30, 0.30))
            out.append(grp(FUN[nome](t, v), 0, 40 * pout, op=1 - pout))
        else:
            out.append(FUN[nome](t, v))
    out.append('</svg>')
    return ''.join(out)
