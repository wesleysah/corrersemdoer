"""Roteiro 6 - O número que muda sua passada (cadência). Cada quadro é função pura do tempo t."""
import sys, math
sys.path.insert(0, '/home/user/m6/tools')
from lib import *

OFF = 0.25          # narração começa em t = OFF
FECHO = 35.95       # fecho entra (logo) depois de 'aos poucos.'
CTA_V = 36.00       # 'Salva esse vídeo e testa no próximo treino.' (na mesma narração)
CTA2 = 38.85        # CTA do app (arquivo separado, 5,44 s)
DUR = OFF + 46.3

CENAS = [('s1', -1.0, 5.82, 'A'), ('s2', 5.82, 10.30, 'L'), ('s3', 10.30, 18.42, 'A'),
         ('s4', 18.42, 25.86, 'L'), ('s5', 25.86, 33.52, 'A'), ('s6', 33.52, FECHO, 'A'),
         ('fecho', FECHO, 99, 'A')]
WIPE_C = (180, 352)


def k(t):
    return t - OFF


# ------------------------------------------------------------------ peças
def card(x, y, w, h, titulo, size=21, sw=3):
    s = rrect(x, y, w, h, 22, BRANCO, NOITE, sw, (6, 7))
    s += text(x + w / 2, y + 36, titulo, size, 800, AZUL, 'middle', -0.04)
    return s


def tag(x, y, label, p, to=None, fill=BRANCO, size=13, color=AZUL, line=AZUL):
    if p <= 0: return ''
    s = ''
    if to is not None:
        lp = E(seg(p, 0.25, 0.75))
        ex, ey = lerp(x, to[0], lp), lerp(y, to[1], lp)
        s += f'<path d="M {x:.2f} {y:.2f} L {ex:.2f} {ey:.2f}" stroke="{line}" stroke-width="2.4" stroke-linecap="round" stroke-dasharray="1 5"/>'
        if lp > 0.98:
            s += f'<circle cx="{to[0]:.2f}" cy="{to[1]:.2f}" r="3.6" fill="{line}"/>'
    pl, _ = pill(0, 0, label, size, fill, color, 800, 2.5, (3, 4))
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


def linha_txt(y, s, v, t0, size=15, color=AZUL):
    return text(180, y, s, size, 600, color, 'middle', -0.02, op=E(seg(v, t0, 0.4)))


CX, CY, CW, CH = 46, 208, 268, 306     # cartão padrão
PX, PY, PW, PH = 62, 258, 236, 190      # painel dentro do cartão


# ------------------------------------------------------------------ corredor de lado (desenho próprio no traço do app)
def ik(hx, hy, ax, ay, l1, l2):
    """joelho de uma perna de 2 segmentos, dobrando para a frente (+x)."""
    dx, dy = ax - hx, ay - hy
    d = min(math.hypot(dx, dy), l1 + l2 - 0.05)
    base = math.atan2(dy, dx)
    a = math.acos(cl((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1))
    ang = base - a
    return hx + l1 * math.cos(ang), hy + l1 * math.sin(ang)


def membro(pts, pele=PELE, w=10):
    d = 'M ' + ' L '.join(f'{x:.2f} {y:.2f}' for x, y in pts)
    return (f'<path d="{d}" fill="none" stroke="{AZUL}" stroke-width="{w + 6}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{pele}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def tenis(x, y, rot):
    s = (f'<path d="M -9 -6 L 10 -6 Q 22 -6 22 3 L 22 5 L -11 5 L -11 -3 Q -11 -6 -9 -6 Z" fill="{BRANCO}" stroke="{AZUL}" stroke-width="2.6" stroke-linejoin="round"/>'
         f'<path d="M -10 3 L 21 3" stroke="{LARANJA_V}" stroke-width="2.6" stroke-linecap="round"/>')
    return f'<g transform="translate({x:.2f} {y:.2f}) rotate({rot:.2f})">{s}</g>'


def corredor(cx, gy, front, back=-30, front_lift=0.0, foot_rot=0.0, knee_glow=0.0, bob=0.0, arm=1.0):
    """corredor visto de lado, correndo para a direita. front/back: x do tornozelo em relação ao quadril."""
    hx, hy = cx, gy - 78 + bob
    l1, l2 = 40, 40
    fa = (cx + front, gy - 8 - front_lift)
    ba = (cx + back, gy - 22)
    fk = ik(hx, hy, *fa, l1, l2)
    bk = ik(hx, hy, *ba, l1, l2)
    s = ''
    # perna de trás (tom mais escuro)
    s += membro([(hx, hy), bk, ba], '#E3A77C')
    s += tenis(ba[0], ba[1] + 3, -28)
    # braço de trás
    sh = (hx + 7, hy - 40)
    s += membro([sh, (sh[0] - 14 * arm, sh[1] + 18), (sh[0] - 4 * arm, sh[1] + 30)], '#E3A77C', 8)
    # tronco (camiseta amarela) e short
    s += (f'<g transform="rotate(8 {hx:.2f} {hy:.2f})">'
          f'<rect x="{hx - 14:.2f}" y="{hy - 50:.2f}" width="28" height="46" rx="12" fill="{AMARELO}" stroke="{AZUL}" stroke-width="3"/>'
          f'<rect x="{hx - 15:.2f}" y="{hy - 10:.2f}" width="30" height="17" rx="6" fill="#2F6BEA" stroke="{AZUL}" stroke-width="3"/>'
          f'</g>')
    # perna da frente
    if knee_glow > 0:
        s += f'<circle cx="{fk[0]:.2f}" cy="{fk[1]:.2f}" r="{13 + 4 * knee_glow:.2f}" fill="{VERMELHO}" opacity="{0.35 * knee_glow:.3f}"/>'
    s += membro([(hx, hy), fk, fa])
    if knee_glow > 0:
        s += f'<circle cx="{fk[0]:.2f}" cy="{fk[1]:.2f}" r="6.5" fill="{VERMELHO}" opacity="{0.9 * knee_glow:.3f}"/>'
    s += tenis(fa[0], fa[1] + 3, foot_rot)
    # cabeça
    hdx, hdy = hx + 12, hy - 66
    s += f'<circle cx="{hdx:.2f}" cy="{hdy:.2f}" r="15" fill="{PELE}" stroke="{AZUL}" stroke-width="3"/>'
    s += f'<path d="M {hdx - 13:.2f} {hdy - 9:.2f} Q {hdx:.2f} {hdy - 15:.2f} {hdx + 13:.2f} {hdy - 9:.2f}" fill="none" stroke="{LARANJA_V}" stroke-width="5" stroke-linecap="round"/>'
    s += f'<path d="M {hdx - 11:.2f} {hdy - 12:.2f} Q {hdx:.2f} {hdy - 20:.2f} {hdx + 11:.2f} {hdy - 12:.2f}" fill="#7A4A2A" stroke="{AZUL}" stroke-width="2.4"/>'
    s += f'<circle cx="{hdx + 7:.2f}" cy="{hdy:.2f}" r="1.9" fill="{AZUL}"/>'
    s += f'<path d="M {hdx + 3:.2f} {hdy + 6:.2f} Q {hdx + 8:.2f} {hdy + 9:.2f} {hdx + 12:.2f} {hdy + 5:.2f}" fill="none" stroke="{AZUL}" stroke-width="2" stroke-linecap="round"/>'
    # braço da frente
    s += membro([sh, (sh[0] + 12 * arm, sh[1] + 16), (sh[0] + 22 * arm, sh[1] + 6)], PELE, 8)
    return s, (hx, hy), fk, fa


# ------------------------------------------------------------------ boneco do app correndo (vista lateral, estilo das ilustrações do app)
AZ, AMA, SHORT, CAB, FAIXA, SOLA = '#2547B5', '#F6DD2B', '#2F6BEA', '#8A4B24', '#FF6B2C', '#FF6B2C'
COXA, CANELA = 60, 58
HIP_Y = -110
DY_CORPO = HIP_Y + 96


def _ik(hx, hy, ax, ay, l1=COXA, l2=CANELA):
    dx, dy = ax - hx, ay - hy
    d = max(1e-3, min(math.hypot(dx, dy), l1 + l2 - 0.4))
    base = math.atan2(dy, dx)
    a = math.acos(cl((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1))
    ang = base - a                      # joelho sempre para a frente
    kx, ky = hx + l1 * math.cos(ang), hy + l1 * math.sin(ang)
    # tornozelo fica no alcance real da perna
    b = math.atan2(ay - ky, ax - kx)
    return (kx, ky), (kx + l2 * math.cos(b), ky + l2 * math.sin(b))


def _pe(p, Lland, Lpush, duty, lift, heel):
    """posição do tornozelo (x, y acima do chão) e giro do pé numa fase p do ciclo."""
    if p < duty:
        s_ = p / duty
        x = Lland - (Lland + Lpush) * s_
        rot = lerp(-heel, 0, IO(cl(s_ / 0.35))) + 24 * IO(cl((s_ - 0.7) / 0.3))
        return x, 0.0, rot
    s_ = (p - duty) / (1 - duty)
    # sai empurrando atrás, calcanhar sobe, joelho puxa a perna e o pé desce na frente
    x = -Lpush + (Lland + Lpush) * IO(cl((s_ - 0.12) / 0.88))
    y = lift * math.sin(math.pi * cl(s_ ** 0.75))
    rot = lerp(24, 34, IO(cl(s_ / 0.35))) if s_ < 0.35 else lerp(34, -heel, IO(cl((s_ - 0.35) / 0.65)))
    return x, y, rot


def _tenis(x, y, rot):
    s = (f'<path d="M -14 -6 Q -14 8 2 8 L 22 8 Q 26 -4 8 -8 Z" fill="#FFFDF8" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>'
         f'<path d="M -12 4 L 22 4" stroke="{SOLA}" stroke-width="4"/>')
    return f'<g transform="translate({x:.2f} {y:.2f}) rotate({rot:.2f})">{s}</g>'


def _membro(pts, cor_in, w_out=24, w_in=16):
    d = 'M ' + ' L '.join(f'{x:.2f} {y:.2f}' for x, y in pts)
    return (f'<path d="{d}" stroke="{AZ}" stroke-width="{w_out}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" stroke="{cor_in}" stroke-width="{w_in}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')


def _cabeca(dor=0.0):
    s = (f'<circle cx="0" cy="-240" r="50" fill="{PELE}" stroke="{AZ}" stroke-width="4"/>'
         f'<path d="M -49 -252 C -46 -300, 46 -300, 49 -252 C 34 -270, -34 -270, -49 -252 Z" fill="{CAB}" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>'
         f'<path d="M -49 -258 Q 0 -280 49 -258 L 48 -246 Q 0 -266 -48 -246 Z" fill="{FAIXA}" stroke="{AZ}" stroke-width="3.4" stroke-linejoin="round"/>'
         f'<circle cx="-28" cy="-224" r="8" fill="rgba(232,96,80,0.38)"/><circle cx="28" cy="-224" r="8" fill="rgba(232,96,80,0.38)"/>')
    if dor < 0.5:
        s += (f'<path d="M -22 -238 Q -15 -247 -8 -238" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
              f'<path d="M 8 -238 Q 15 -247 22 -238" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
              f'<path d="M -15 -224 Q 0 -204 15 -224 Z" fill="{AZ}" stroke="{AZ}" stroke-width="3" stroke-linejoin="round"/>'
              f'<path d="M -10 -222 L 10 -222" stroke="#fff" stroke-width="4"/>')
    else:
        # careta de tranco: olhos apertados e boca torta
        s += (f'<path d="M -23 -246 L -10 -240 L -23 -234" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
              f'<path d="M 23 -246 L 10 -240 L 23 -234" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
              f'<path d="M -14 -216 Q -7 -222 0 -216 Q 7 -210 14 -216" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
              f'<path d="M 44 -268 Q 50 -256 44 -252 Q 38 -256 44 -268 Z" fill="#8CCBEF" stroke="{AZ}" stroke-width="2.6" stroke-linejoin="round"/>')
    return s


class Passada:
    """ciclo de corrida com fase integrada no tempo (a cadência pode mudar sem pulo)."""
    def __init__(self, v0, v1, params):
        # params(v) -> dict(T, Lland, Lpush, lift, heel)
        self.v0, self.params, self.dt = v0, params, 0.002
        n = int((v1 - v0) / self.dt) + 2
        ph, g = [0.0], [0.0]
        for i in range(1, n):
            P = params(v0 + (i - 0.5) * self.dt)
            ph.append(ph[-1] + self.dt * P['k'] / P['T'])
            g.append(g[-1] + self.dt * P['k'])
        self.ph, self.g = ph, g

    def tempo(self, v):
        i = (v - self.v0) / self.dt
        i0 = int(cl(i, 0, len(self.g) - 2))
        return self.g[i0] + (self.g[i0 + 1] - self.g[i0]) * cl(i - i0)

    def fase(self, v):
        i = (v - self.v0) / self.dt
        i0 = int(cl(i, 0, len(self.ph) - 2))
        f = i - i0
        return self.ph[i0] + (self.ph[i0 + 1] - self.ph[i0]) * cl(f)

    def pousos(self, v0, v1):
        """instantes em que um pé toca o chão (fase de cada perna cruza 0)."""
        out = []
        v = v0
        prev = self.fase(v0)
        while v < v1:
            v += 0.004
            cur = self.fase(v)
            for off in (0.0, 0.5):
                if math.floor(cur + off) > math.floor(prev + off): out.append(v)
            prev = cur
        return out


VEL = 300.0   # velocidade do chão (unidades do desenho por segundo), igual nas duas cenas


def boneco(pas, v, dor=0.0, joelho=0.0):
    """desenha o boneco no sistema do app (chão em y=0, quadril em x=0). Devolve svg e pontos úteis."""
    P = pas.params(v)
    T, Ll, Lp, lift, heel = P['T'], P['Lland'], P['Lpush'], P['lift'], P['heel']
    duty = cl((Ll + Lp) / (VEL * T), 0.18, 0.48)
    ph = pas.fase(v)
    pa, pb = ph % 1, (ph + 0.5) % 1
    # quadril desce no meio do apoio e sobe no voo
    bob = 4 * math.cos(2 * math.pi * 2 * (pa - duty / 2))
    hy = HIP_Y + bob
    legs = []
    for p_, hx in ((pb, -9), (pa, 10)):
        x, y, rot = _pe(p_, Ll, Lp, duty, lift, heel)
        ank = (x + hx * 0.3, -9 - y)
        kn, ank = _ik(hx, hy, *ank)
        legs.append((p_, hx, kn, ank, rot, p_ < duty))
    s = f'<ellipse cx="6" cy="2" rx="58" ry="8" fill="{AZ}" opacity="0.14"/>'
    # pernas: a de trás um pouco mais escura
    for i, (p_, hx, kn, ank, rot, apoio) in enumerate(legs):
        cor = '#E3A77C' if i == 0 else PELE
        if i == 1 and joelho > 0:
            pass
        s += _membro([(hx, hy), kn, ank], cor)
        s += _tenis(ank[0] + 6, ank[1] + 1, rot)
    # brilho de dor no joelho da perna que está no chão (a mais à frente no apoio)
    jk = None
    for p_, hx, kn, ank, rot, apoio in legs:
        if apoio and (jk is None or ank[0] > jk[1][0]): jk = (kn, ank)
    if jk is None: jk = (legs[1][2], legs[1][3])
    if joelho > 0:
        kx, ky = jk[0]
        s += f'<circle cx="{kx:.2f}" cy="{ky:.2f}" r="{20 + 6 * joelho:.2f}" fill="{VERMELHO}" opacity="{0.30 * joelho:.3f}"/>'
        s += f'<circle cx="{kx:.2f}" cy="{ky:.2f}" r="10" fill="none" stroke="{VERMELHO}" stroke-width="4" opacity="{0.9 * joelho:.3f}"/>'
    # braços opostos às pernas: frente = perna de trás avançando
    fa_ = cl((legs[1][3][0] + Lp) / (Ll + Lp + 1e-6))   # perna da frente adiantada
    fb_ = cl((legs[0][3][0] + Lp) / (Ll + Lp + 1e-6))
    def braco(lado, up):
        sx = 36 * lado
        el = (lerp(60, 58, up) * lado, lerp(-150, -160, up) + bob)
        hd = (lerp(50, 82, up) * lado if lado > 0 else lerp(-46, -74, up), lerp(-122, -186, up) + bob)
        if lado < 0:
            hd = (lerp(-50, -82, up), lerp(-122, -186, up) + bob)
        sh = (sx, -180 + bob)
        return _membro([sh, el, hd], AMA, 26, 18) + f'<circle cx="{hd[0]:.2f}" cy="{hd[1]:.2f}" r="10" fill="{PELE}" stroke="{AZ}" stroke-width="4"/>'
    up_dir = IO(fb_)          # braço da frente sobe quando a perna de trás avança
    up_esq = IO(fa_)
    corpo = ''
    corpo += braco(-1, up_esq)
    corpo += (f'<path d="M -36 {-118 + bob:.2f} L 36 {-118 + bob:.2f} L 38 {-86 + bob:.2f} L 4 {-86 + bob:.2f} L 0 {-96 + bob:.2f} L -4 {-86 + bob:.2f} L -38 {-86 + bob:.2f} Z" '
              f'fill="{SHORT}" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>')
    corpo += f'<rect x="-40" y="{-202 + bob:.2f}" width="80" height="90" rx="30" fill="{AMA}" stroke="{AZ}" stroke-width="4"/>'
    corpo += f'<rect x="-18" y="{-172 + bob:.2f}" width="36" height="26" rx="5" fill="#FFFDF8" stroke="{AZ}" stroke-width="3"/>'
    corpo += f'<path d="M -10 {-162 + bob:.2f} L 10 {-162 + bob:.2f} M -10 {-155 + bob:.2f} L 4 {-155 + bob:.2f}" stroke="{AZ}" stroke-width="2.6" stroke-linecap="round"/>'
    corpo += braco(1, up_dir)
    corpo += f'<g transform="translate(0 {bob * 1.15:.2f}) rotate({2.5 * math.sin(2 * math.pi * 2 * pa):.2f} 0 -200)">{_cabeca(dor)}</g>'
    # tronco levemente inclinado para a frente
    s += f'<g transform="rotate(4 0 {hy:.2f}) translate(0 {DY_CORPO})">{corpo}</g>'
    return s, hy, jk


def chao_corre(x0, x1, y, v, vel_px, op=1.0, col=AZUL):
    """tracinhos do chão andando para trás (esteira), na mesma velocidade dos pés."""
    if op <= 0: return ''
    sp = 30
    off = (PAS.tempo(v) * vel_px) % sp
    s = f'<path d="M {x0} {y} L {x1} {y}" stroke="{col}" stroke-width="3" stroke-linecap="round" opacity="{0.45 * op:.3f}"/>'
    x = x1 + sp - off
    while x > x0 - sp:
        a, b = max(x, x0 + 4), min(x + 12, x1 - 4)
        if b > a:
            s += f'<path d="M {a:.2f} {y + 8} L {b:.2f} {y + 8}" stroke="{col}" stroke-width="2.6" stroke-linecap="round" opacity="{0.28 * op:.3f}"/>'
        x -= sp
    return s


def chao(x0, x1, y, op=1.0):
    return f'<path d="M {x0} {y} L {x1} {y}" stroke="{AZUL}" stroke-width="3" stroke-linecap="round" opacity="{0.45 * op:.3f}"/>'


def guia(x, y0, y1, p, col):
    """linha tracejada vertical do quadril ao chão."""
    if p <= 0: return ''
    ye = lerp(y0, y1, E(p))
    return f'<path d="M {x:.2f} {y0:.2f} L {x:.2f} {ye:.2f}" stroke="{col}" stroke-width="2.6" stroke-dasharray="5 5" stroke-linecap="round"/>'


def regua(x0, x1, y, p, col):
    """distância horizontal entre a linha do corpo e o pé."""
    if p <= 0: return ''
    xe = lerp(x0, x1, E(p))
    s = f'<path d="M {x0:.2f} {y:.2f} L {xe:.2f} {y:.2f}" stroke="{col}" stroke-width="3.2" stroke-linecap="round"/>'
    s += f'<path d="M {x0:.2f} {y - 6:.2f} L {x0:.2f} {y + 6:.2f}" stroke="{col}" stroke-width="3.2" stroke-linecap="round"/>'
    if p > 0.6:
        s += f'<path d="M {x1:.2f} {y - 6:.2f} L {x1:.2f} {y + 6:.2f}" stroke="{col}" stroke-width="3.2" stroke-linecap="round" opacity="{cl((p - .6) * 3):.3f}"/>'
    return s


def ondas(x, y, p, col=VERMELHO, n=3):
    """ondas de impacto."""
    if p <= 0 or p >= 1: return ''
    s = ''
    for i in range(n):
        q = cl(p * 1.4 - i * 0.18)
        if q <= 0 or q >= 1: continue
        r = 8 + 22 * E(q)
        s += f'<path d="M {x - r:.2f} {y:.2f} A {r:.2f} {r * 0.55:.2f} 0 0 1 {x + r:.2f} {y:.2f}" fill="none" stroke="{col}" stroke-width="3" stroke-linecap="round" opacity="{1 - q:.3f}"/>'
    return s


def seta_h(x0, x1, y, p, col=AZUL, sw=4):
    if p <= 0: return ''
    xe = lerp(x0, x1, E(p))
    dr = 1 if x1 > x0 else -1
    s = f'<path d="M {x0:.2f} {y:.2f} L {xe:.2f} {y:.2f}" stroke="{col}" stroke-width="{sw}" stroke-linecap="round"/>'
    if p > 0.35:
        a = cl((p - 0.35) / 0.4)
        s += (f'<path d="M {xe - dr * 8 * a:.2f} {y - 8 * a:.2f} L {xe:.2f} {y:.2f} L {xe - dr * 8 * a:.2f} {y + 8 * a:.2f}" fill="none" '
              f'stroke="{col}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>')
    return s


def pegada(x, y, rot, op=1.0, col=AZUL, sc=0.78):
    s = (f'<path d="M -5.6 -3 Q -6.2 -13 0 -13.6 Q 6.2 -13 5.6 -3 Q 5 2.6 0 2.8 Q -5 2.6 -5.6 -3 Z" fill="{col}"/>'
         f'<path d="M -4.4 6.4 Q -4.4 4.6 0 4.6 Q 4.4 4.6 4.4 6.4 L 4 10.2 Q 3.6 13.4 0 13.4 Q -3.6 13.4 -4 10.2 Z" fill="{col}"/>')
    return f'<g transform="translate({x:.2f} {y:.2f}) rotate({rot:.2f}) scale({sc})" opacity="{op:.3f}">{s}</g>'


# ------------------------------------------------------------------ cena 1: gancho
def cena1(t, v):
    s = ''
    lines = [[('O', CREME), ('número', AMARELO_C), ('que', CREME)],
             [('muda', CREME), ('sua', CREME)],
             [('passada', AMARELO_C)]]
    s += title(180, 92, lines, 32, v, -0.15, 0.08, lh=1.12)
    cx, cy, r = 180, 384, 116
    s += palco(cx, cy, r, B(seg(v, 0.05, 0.5)))
    gy = 464
    # chão andando
    pr = seg(v, 0.30, 0.5)
    if pr > 0:
        ln = ''
        for i in range(6):
            x = 92 + ((i * 32 - v * 70) % 192)
            op = cl(min(x - 92, 268 - x) / 28)
            ln += f'<path d="M {x:.2f} {gy} l 15 0" stroke="{AZUL}" stroke-width="3" stroke-linecap="round" opacity="{0.35 * op:.3f}"/>'
        s += f'<g opacity="{cl(pr * 2):.3f}">{ln}</g>'
        g = art('corre', 0, 0, 136, 150, t)
        s += grp(g, cx - 68, gy - 150, B(pr), ox=68, oy=150)
    # contador '? passos/min' que vira 'cadência'
    pq = seg(v, 0.55, 0.45)
    flip = seg(v, 4.62, 0.36)
    if pq > 0:
        sx = 1 - 2 * flip if flip < 0.5 else 2 * flip - 1
        if flip < 0.5:
            pl, _ = pill(0, 0, '? passos/min', 15, BRANCO, AZUL, 800, 3, (4, 5), padx=16, h=36)
        else:
            pl, _ = pill(0, 0, 'cadência', 17, AMARELO_C, NOITE, 800, 3, (4, 5), padx=20, h=38)
        bob = 2.5 * math.sin(v * 3.2)
        s += f'<g transform="translate(180 {286 + bob:.2f}) scale({max(abs(sx), 0.02) * B(pq):.4f} {B(pq):.4f})">{pl}</g>'
    return s


# ------------------------------------------------------------------ cena 2: o que é cadência
STEP_T0, STEP_DT = 8.00, 0.045


def cena2(t, v):
    s = card(CX, CY, CW, CH, 'Cadência')
    inner = ''
    # contador
    n = int(cl((v - STEP_T0) / STEP_DT, 0, 999)) if v > STEP_T0 else 0
    val = min(160, n * 4)
    pc = seg(v, 6.10, 0.45)
    if pc > 0:
        cnt = text(180, 338, str(val), 52, 800, AZUL, 'middle', -0.05)
        cnt += text(180, 362, 'por minuto', 13, 700, AZUL, 'middle', -0.01, op=E(seg(v, 8.88, 0.4)))
        pop = 1 + 0.06 * math.exp(-((v - STEP_T0) % STEP_DT) * 30) if STEP_T0 < v < STEP_T0 + 40 * STEP_DT else 1
        inner += grp(cnt, 0, 0, B(pc) * pop, ox=180, oy=320)
    # pegadas na pista (vista de cima), alternando esquerdo e direito, entram a cada passo
    py = 410
    inner += f'<rect x="{PX + 14}" y="{py - 22}" width="{PW - 28}" height="44" rx="12" fill="{CREME}" stroke="{AZUL}" stroke-width="2" opacity="{cl(pc * 2):.3f}"/>'
    if v > 7.55:
        k_ = int((v - 7.55) / 0.26)
        scroll = ((v - 7.55) % 0.26) / 0.26 * 32
        for j in range(10):
            idx = k_ - j
            if idx < 0: break
            x = 262 - j * 32 - scroll + 32
            if x < PX + 24 or x > PX + PW - 26: continue
            yy = py - 9 if idx % 2 == 0 else py + 9
            age = (v - 7.55) - idx * 0.26
            op = cl(age * 6) * cl((x - PX - 24) / 26)
            inner += pegada(x, yy, 90, op)
    s += painel(PX, PY, PW, PH, inner)
    s += tag(108, PY + 26, 'pés no chão', seg(v, 7.62, 0.5), to=(100, py - 18))
    s += tag(256, PY + 26, '1 minuto', seg(v, 8.88, 0.5), fill=AMARELO_C)
    s += linha_txt(CY + CH - 37, 'Pés no chão', v, 7.70)
    s += linha_txt(CY + CH - 18, 'em um minuto.', v, 8.95)
    return s


# ------------------------------------------------------------------ cenas 3 e 4: o mesmo corredor, da passada longa à curta
def _par(v):
    q = IO(seg(v, 18.70, 1.9))     # 'Aumentando de cinco a dez por cento os passos'
    # câmera lenta no pouso do pé: 'aterrissa lá na frente e freia' e 'o pé cai mais perto do corpo'
    k = 1 - 0.72 * IO(seg(v, 13.25, 0.45)) * (1 - IO(seg(v, 15.95, 0.45)))
    k *= 1 - 0.72 * IO(seg(v, 23.55, 0.45)) * (1 - IO(seg(v, 25.20, 0.40)))
    return dict(k=k, T=lerp(0.84, 0.70, q), Lland=lerp(68, 14, q), Lpush=lerp(38, 44, q), lift=lerp(38, 46, q), heel=lerp(22, 4, q))


PAS = Passada(9.0, 27.0, _par)
POUSOS = PAS.pousos(10.4, 25.9)
SC_B = 0.52


def _pouso_recente(v, janela):
    ult = None
    for x in POUSOS:
        if x <= v: ult = x
        else: break
    return (v - ult) if ult is not None and v - ult < janela else None


def cena3(t, v):
    s = card(CX, CY, CW, CH, 'Poucos passos')
    gy, cx = 440, 140
    kg = seg(v, 16.48, 0.4) * (1 - seg(v, 18.1, 0.3))
    dor = 1.0 if 17.55 < v < 18.35 else 0.0
    shake = math.sin(v * 46) * 1.4 * cl(seg(v, 17.70, 0.15) * (1 - seg(v, 17.70, 0.6)) * 3)
    inner = chao_corre(PX + 12, PX + PW - 12, gy, v, VEL * SC_B, cl(seg(v, 10.45, 0.4) * 2))
    pc = seg(v, 10.50, 0.5)
    P = _par(v)
    xl = cx + (P['Lland'] + 2) * SC_B
    if pc > 0:
        fig, hy, jk = boneco(PAS, v, dor, kg)
        inner += grp(f'<g transform="translate({cx + shake:.2f} {gy}) scale({SC_B})">{fig}</g>', 0, 0, B(pc), ox=cx, oy=gy)
        # linha do quadril até o chão e marca de onde o pé pousa
        inner += guia(cx + 2, gy + HIP_Y * SC_B, gy, seg(v, 14.40, 0.4), VERMELHO)
        pm = seg(v, 13.50, 0.4)
        if pm > 0:
            inner += f'<path d="M {xl - 5:.2f} {gy - 5:.2f} L {xl + 5:.2f} {gy + 5:.2f} M {xl + 5:.2f} {gy - 5:.2f} L {xl - 5:.2f} {gy + 5:.2f}" stroke="{VERMELHO}" stroke-width="3" stroke-linecap="round" opacity="{cl(pm * 2):.3f}"/>'
        inner += regua(cx + 2, xl, gy + 9, seg(v, 14.60, 0.5), VERMELHO)
        # freio: ondas no pouso do pé
        if v > 15.20:
            q = _pouso_recente(v, 0.45)
            if q is not None: inner += ondas(xl, gy + 1, q / 0.45)
    s += painel(PX, PY, PW, PH, inner, BOX_RS)
    pb = seg(v, 15.28, 0.45)
    if pb > 0:
        p_, _ = pill(0, 0, 'freia', 13, VERMELHO, '#FFFFFF', 800, 2.5, (3, 4))
        s += grp(p_, 258, PY + 30, B(pb))
        s += seta_h(266, 236, PY + 58, seg(v, 15.45, 0.45), VERMELHO, 3.4)
    s += tag(262, PY + 120, 'joelho', seg(v, 16.48, 0.5))
    s += grp(badge(0, 0, False, 19, 3.5), CX + CW - 8, CY + 6, B(seg(v, 15.30, 0.45)))
    s += linha_txt(CY + CH - 37, 'Passada longa', v, 12.70)
    s += linha_txt(CY + CH - 18, 'freia o corpo.', v, 15.30)
    return s


def cena4(t, v):
    s = card(CX, CY, CW, CH, 'Um pouco mais')
    gy, cx = 440, 120
    inner = chao_corre(PX + 12, PX + PW - 12, gy, v, VEL * SC_B)
    pc = seg(v, 18.30, 0.3)
    P = _par(v)
    xl = cx + (P['Lland'] + 2) * SC_B
    fig, hy, jk = boneco(PAS, v)
    inner += f'<g transform="translate({cx:.2f} {gy}) scale({SC_B})">{fig}</g>'
    inner += guia(cx + 2, gy + HIP_Y * SC_B, gy, seg(v, 23.85, 0.4), VERDE)
    pm = seg(v, 23.95, 0.4)
    if pm > 0:
        inner += f'<circle cx="{xl:.2f}" cy="{gy:.2f}" r="{4.5 * B(pm):.2f}" fill="{VERDE}" stroke="{NOITE}" stroke-width="1.6"/>'
    inner += regua(cx + 2, max(xl, cx + 9), gy + 9, seg(v, 24.10, 0.5), VERDE)
    s += painel(PX, PY, PW, PH, inner)
    s += tag(236, PY + 26, '+5 a 10%', seg(v, 19.20, 0.5), fill=AMARELO_C)
    s += tag(236, PY + 56, 'mesma velocidade', seg(v, 21.36, 0.5), size=11)
    s += grp(badge(0, 0, True, 19, 3.5), CX + CW - 8, CY + 6, B(seg(v, 24.68, 0.45)))
    s += linha_txt(CY + CH - 37, 'Mesma velocidade,', v, 21.40)
    s += linha_txt(CY + CH - 18, 'passo mais curto.', v, 23.20)
    return s


# ------------------------------------------------------------------ cena 5: como medir
CONT_T0, CONT_T1 = 28.10, 30.05


def cronometro(cx, cy, r, prog, count, v):
    s = f'<circle cx="{cx + 5}" cy="{cy + 6}" r="{r}" fill="{NOITE}"/>'
    s += f'<rect x="{cx - 8}" y="{cy - r - 13}" width="16" height="10" rx="3" fill="{AZUL}" stroke="{NOITE}" stroke-width="2.5"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{CREME}" stroke="{NOITE}" stroke-width="3.5"/>'
    rr = r - 8
    if prog > 0:
        a1 = math.radians(360 * min(prog, 0.9999) - 90)
        large = 1 if prog > 0.5 else 0
        x1, y1 = cx + rr * math.cos(a1), cy + rr * math.sin(a1)
        s += f'<path d="M {cx} {cy - rr} A {rr} {rr} 0 {large} 1 {x1:.2f} {y1:.2f}" fill="none" stroke="{LARANJA}" stroke-width="7" stroke-linecap="round"/>'
    s += text(cx, cy + 9, str(count), 30, 800, AZUL, 'middle', -0.05)
    s += text(cx, cy + 26, 'toques', 10, 700, AZUL, 'middle', -0.01)
    return s


def cena5(t, v):
    s = card(CX, CY, CW, CH, 'Como medir')
    inner = ''
    pc = seg(v, 26.05, 0.5)
    prog = cl((v - CONT_T0) / (CONT_T1 - CONT_T0))
    count = int(40 * prog)
    if pc > 0:
        inner += grp(cronometro(180, 336, 50, prog, count, v), 0, 0, B(pc), ox=180, oy=336)
    # equação: x 4 = 160, depois sobe um pouquinho
    p4 = seg(v, 30.12, 0.45)
    pr = seg(v, 30.72, 0.45)
    up = seg(v, 32.10, 1.2)
    val = 160 + int(8 * E(up))
    if p4 > 0:
        pl, w4 = pill(0, 0, '× 4', 15, AMARELO_C, NOITE, 800, 2.5, (3, 4), padx=14, h=32)
        inner += grp(pl, 122, 418, B(p4))
    if pr > 0:
        inner += text(156, 423, '=', 18, 800, AZUL, 'middle', 0, op=cl(pr * 2))
        lab = f'{val} /min'
        fill = VERDE if up > 0.02 else BRANCO
        col = '#FFFFFF' if up > 0.02 else AZUL
        pl, wr = pill(0, 0, lab, 15, fill, col, 800, 2.5, (3, 4), padx=14, h=32)
        inner += grp(pl, 218, 418, B(pr))
        if up > 0:
            inner += f'<g opacity="{cl(up * 3):.3f}"><path d="M {268} {402 - 6 * E(up):.2f} l 6 -7 l 6 7" fill="none" stroke="{VERDE}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" transform="translate(0 -2)"/></g>'
    s += painel(PX, PY, PW, PH, inner)
    s += tag(108, PY + 28, '1 pé', seg(v, 28.00, 0.5))
    s += tag(252, PY + 28, '30 s', seg(v, 29.00, 0.5), fill=AMARELO_C)
    s += linha_txt(CY + CH - 37, 'Conta um pé em 30 s', v, 26.95)
    s += linha_txt(CY + CH - 18, 'e multiplica por 4.', v, 30.15)
    return s


# ------------------------------------------------------------------ cena 6: frase de fechamento
def cena6(t, v):
    s = ''
    lines = [[('Mudança', AMARELO_C)],
             [('pequena,', AMARELO_C)],
             [('aos', CREME), ('poucos.', CREME)]]
    s += title(180, 92, lines, 32, v, 33.55, 0.22, lh=1.12)
    cx, cy, r = 180, 384, 112
    s += palco(cx, cy, r, B(seg(v, 33.65, 0.5)))
    pr = seg(v, 33.80, 0.5)
    if pr > 0:
        gy = 460
        ln = ''
        for i in range(6):
            x = 92 + ((i * 32 - (v - 33) * 70) % 192)
            op = cl(min(x - 92, 268 - x) / 28)
            ln += f'<path d="M {x:.2f} {gy} l 16 0" stroke="{AZUL}" stroke-width="3" stroke-linecap="round" opacity="{0.35 * op:.3f}"/>'
        s += f'<g opacity="{cl(pr * 2):.3f}">{ln}</g>'
        g = art('tec_passada', 0, 0, 140, 154, t)
        s += grp(g, cx - 70, gy - 154, B(pr), ox=70, oy=154)
    return s


# ------------------------------------------------------------------ fecho
def salvar_icone(cx, cy, sc):
    if sc <= 0: return ''
    d = 'M -11 -15 L 11 -15 Q 14 -15 14 -12 L 14 16 L 0 6 L -14 16 L -14 -12 Q -14 -15 -11 -15 Z'
    s = f'<circle cx="3" cy="4" r="30" fill="{NOITE}"/><circle cx="0" cy="0" r="30" fill="{CREME}" stroke="{NOITE}" stroke-width="3"/>'
    s += f'<path d="{d}" fill="{AMARELO_C}" stroke="{NOITE}" stroke-width="3" stroke-linejoin="round"/>'
    return f'<g transform="translate({cx:.2f} {cy:.2f}) scale({sc:.4f})">{s}</g>'


BPM = 160


def metronomo(cx, cy, sc, v, t0):
    """metrônomo do 'Ritmo dos passos': pêndulo no tempo de 160 batidas por minuto."""
    if sc <= 0.001: return ''
    s = ''
    body = 'M -30 40 L -16 -42 Q -14 -48 -8 -48 L 8 -48 Q 14 -48 16 -42 L 30 40 Q 31 46 25 46 L -25 46 Q -31 46 -30 40 Z'
    s += f'<path d="{body}" transform="translate(5 6)" fill="{NOITE}"/>'
    s += f'<path d="{body}" fill="{CREME}" stroke="{NOITE}" stroke-width="3" stroke-linejoin="round"/>'
    s += f'<rect x="-22" y="24" width="44" height="12" rx="4" fill="{LARANJA}" stroke="{NOITE}" stroke-width="2.5"/>'
    # pêndulo
    beat = 60 / BPM
    ph = (v - t0) / beat if v > t0 else 0
    ang = 24 * math.sin(math.pi * ph) if v > t0 else 0
    s += (f'<g transform="translate(0 26) rotate({ang:.2f})">'
          f'<path d="M 0 0 L 0 -62" stroke="{AZUL}" stroke-width="3.6" stroke-linecap="round"/>'
          f'<rect x="-7" y="-46" width="14" height="10" rx="3" fill="{AMARELO_C}" stroke="{NOITE}" stroke-width="2.2"/>'
          f'</g>')
    s += f'<circle cx="0" cy="26" r="4" fill="{NOITE}"/>'
    # ondas da batida
    if v > t0:
        q = (ph % 1)
        for side in (-1, 1):
            r = 40 + 16 * E(q)
            s += (f'<path d="M {side * r:.2f} -22 Q {side * (r + 6):.2f} -2 {side * r:.2f} 18" fill="none" stroke="{AMARELO_C}" '
                  f'stroke-width="3" stroke-linecap="round" opacity="{(1 - q) * 0.9:.3f}"/>')
    return grp(s, cx, cy, sc)


# toques na fileira da batida do app (Sem batida, 150, 160, 170), no tempo do CTA
TOQUES = [(CTA2 + 1.70, 150), (CTA2 + 2.45, 160), (CTA2 + 3.20, 170), (CTA2 + 4.00, 160)]
FIM_BATIDA = DUR - OFF - 0.25


def batidas():
    """lista (v, bpm) de cada bip, igual ao app: o bip começa no toque e repete a cada 60/bpm."""
    out = []
    for i, (t0, bpm) in enumerate(TOQUES):
        t1 = TOQUES[i + 1][0] if i + 1 < len(TOQUES) else FIM_BATIDA
        x = t0
        while x < t1 - 0.02:
            out.append((x, bpm)); x += 60 / bpm
    return out


BATIDAS = batidas()


def estado_batida(v):
    ativo, t_toque = 'Sem batida', None
    for t0, bpm in TOQUES:
        if v >= t0: ativo, t_toque = bpm, t0
    ult = None
    for x, _ in BATIDAS:
        if x <= v: ult = x
        else: break
    return ativo, t_toque, ult


def celular(cx, cy, sc, t, v):
    """celular com a tela do treino do app: fileira da batida (Sem batida, 150, 160, 170)."""
    if sc <= 0.001: return ''
    W_, H_ = 214, 218
    x0, y0 = -W_ / 2, -H_ / 2
    s = rrect(x0, y0, W_, H_, 28, '#10183A', NOITE, 3, (6, 7))
    sx, sy, sw_, sh_ = x0 + 7, y0 + 7, W_ - 14, H_ - 14
    s += f'<clipPath id="cel"><rect x="{sx}" y="{sy}" width="{sw_}" height="{sh_}" rx="22"/></clipPath>'
    tela = f'<rect x="{sx}" y="{sy}" width="{sw_}" height="{sh_}" fill="{LARANJA}"/>'
    tela += text(sx + 22, sy + 17, '9:41', 9, 700, CREME, 'middle', 0)
    tela += f'<rect x="{sx + sw_ - 30}" y="{sy + 10}" width="16" height="7" rx="2.5" fill="{CREME}"/>'
    tela += f'<rect x="{-24}" y="{sy + 8}" width="48" height="11" rx="5.5" fill="#10183A"/>'
    tela += text(0, sy + 42, 'Corre!', 21, 800, CREME, 'middle', -0.03)
    tela += text(0, sy + 56, 'Leve: dá pra conversar.', 9.5, 700, CREME, 'middle', -0.01, op=0.92)
    # cronômetro do trecho descendo
    rest = max(0, 118 - int(max(0, v - CTA2)))
    tela += text(0, sy + 90, f'{rest // 60}:{rest % 60:02d}', 32, 800, CREME, 'middle', -0.04)
    ativo, t_toque, ult = estado_batida(v)
    q = (v - ult) if ult is not None else 9
    hit = math.exp(-q * 14) if ult is not None else 0
    # corredor do app no ritmo
    bob = -3 * hit
    g = art('corre', 0, 0, 54, 59, t)
    tela += grp(g, -27, sy + 96 + bob)
    # fileira da batida (mesma do app)
    ry = sy + 168
    labels = ['Sem batida', 150, 160, 170]
    fs = 9.6
    ws = [tw(str(l), fs, 800, -0.01) + (16 if l == 'Sem batida' else 15) for l in labels]
    gap = 4
    tot = sum(ws) + gap * 3
    xx = -tot / 2
    for l, w in zip(labels, ws):
        on = (l == ativo)
        pcx = xx + w / 2
        bump = 1 + 0.10 * hit if (on and l != 'Sem batida') else 1
        fill = BRANCO if on else 'none'
        col = AZUL if on else CREME
        pl = (f'<rect x="{-w / 2:.2f}" y="-10.5" width="{w:.2f}" height="21" rx="10.5" fill="{fill}" stroke="{BRANCO}" stroke-width="2"/>'
              + text(0, 3.6, str(l), fs, 800, col, 'middle', -0.01))
        tela += grp(pl, pcx, ry, bump)
        # toque: círculo que abre onde o dedo encostou
        if on and t_toque is not None and 0 <= v - t_toque < 0.5:
            pq = (v - t_toque) / 0.5
            tela += f'<circle cx="{pcx:.2f}" cy="{ry}" r="{6 + 18 * E(pq):.2f}" fill="{BRANCO}" opacity="{0.55 * (1 - pq):.3f}"/>'
        # anel da batida no botão ativo
        if on and l != 'Sem batida' and q < 0.35:
            pq = q / 0.35
            tela += (f'<rect x="{-w / 2 - 5 * E(pq):.2f}" y="{-10.5 - 5 * E(pq):.2f}" width="{w + 10 * E(pq):.2f}" height="{21 + 10 * E(pq):.2f}" '
                     f'rx="{10.5 + 5 * E(pq):.2f}" fill="none" stroke="{AMARELO_C}" stroke-width="2.4" opacity="{1 - pq:.3f}" '
                     f'transform="translate({pcx:.2f} {ry})"/>')
        xx += w + gap
    # legenda: 'passos por minuto' vira o selo '3 velocidades'
    p3 = seg(v, CTA2 + 3.25, 0.40)
    lop = 0.9 * cl(seg(v, CTA2 + 1.70, 0.4)) * (1 - cl(p3 * 3))
    tela += text(0, ry + 24, 'passos por minuto', 9, 700, CREME, 'middle', -0.01, op=lop)
    if p3 > 0:
        pl = (f'<rect x="-46" y="-9" width="92" height="18" rx="9" fill="{AMARELO_C}" stroke="{NOITE}" stroke-width="2"/>'
              + text(0, 3.4, '3 velocidades', 10, 800, NOITE, 'middle', -0.01))
        tela += grp(pl, 0, ry + 21, B(p3))
    s += f'<g clip-path="url(#cel)">{tela}</g>'
    return grp(s, cx, cy, sc)


def fecho(t, v):
    s = ''
    t0 = FECHO - 0.10
    s += logo(180, 84, 38, t=v, t0=t0)
    # fase A: salvar o vídeo
    pa = IO(seg(v, CTA2 - 0.30, 0.35))
    if pa < 1:
        a_ = title(180, 240, [[('Salva', CREME), ('pra', CREME), ('testar', CREME)],
                              [('no', AMARELO_C), ('próximo', AMARELO_C), ('treino.', AMARELO_C)]], 22, v, CTA_V + 0.05, 0.13, lh=1.2)
        ps = seg(v, CTA_V + 0.15, 0.45)
        bounce = 1 + 0.05 * math.exp(-3 * max(v - CTA_V - 0.8, 0)) * math.sin(max(v - CTA_V - 0.8, 0) * 12) if v > CTA_V + 0.8 else 1
        a_ += salvar_icone(180, 372, B(ps) * bounce)
        s += grp(a_, 0, -26 * pa, op=1 - pa)
    # fase B: CTA do app com a tela da batida do app
    if v >= CTA2 - 0.05:
        s += celular(180, 346, B(seg(v, CTA2 + 0.15, 0.5)), t, v)
        lw = tw('Começar hoje', 20, 800, -0.02)
        aw = 18
        bw_ = lw + 10 + aw + 60
        bt = rrect(-bw_ / 2, -25, bw_, 50, 25, LARANJA, NOITE, 3, (5, 6))
        x0 = -bw_ / 2 + 30
        bt += text(x0, 7.2, 'Começar hoje', 20, 800, '#FFFFFF', 'start', -0.02)
        ax_ = x0 + lw + 10
        bt += (f'<path d="M {ax_:.2f} 0 L {ax_ + aw:.2f} 0 M {ax_ + aw - 6:.2f} -6 L {ax_ + aw:.2f} 0 L {ax_ + aw - 6:.2f} 6" '
               f'fill="none" stroke="#FFFFFF" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>')
        tb = CTA2 + 4.45
        pb = seg(v, tb, 0.5)
        pulse = 1 + 0.035 * max(0, math.sin((v - tb - 0.6) * 4.2)) if v > tb + 0.6 else 1
        s += grp(bt, 180, 498, B(pb) * pulse)
        hp, _ = pill(0, 0, '@corrersemdoer', 15, BRANCO, AZUL, 800, 2.5, (3, 4), padx=18, h=34)
        s += grp(hp, 180, 558, B(seg(v, CTA2 + 5.05, 0.45)))
    return s


FUN = {'s1': cena1, 's2': cena2, 's3': cena3, 's4': cena4, 's5': cena5, 's6': cena6, 'fecho': fecho}


def mini(kind, op=1.0, dy=0.0):
    if op <= 0: return ''
    g = logo(180, 96 + dy, 23, AMARELO_C, sw=2)
    return f'<g opacity="{op:.3f}">{g}</g>'


def mini_state(v):
    pin = seg(v, 5.67, 0.45)
    pout = seg(v, 33.30, 0.35)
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
