"""Motion: o que é pace (com humor). Paleta verde mata + verde petróleo. Cada quadro é função pura do tempo t."""
import sys, math, re
import smil
sys.path.insert(0, '/home/user/resp/tools')
from lib import *
from props import fones, notinhas, etiqueta
FONES = True
ETIQUETA = True  # etiqueta do tênis novo (R$ 899): só nos vídeos em que ela faz parte da piada
ETI_LABEL, ETI_SC, ETI_W = 'R$ 899', 1.0, 1.0  # texto, escala e largura relativa da etiqueta


def eti(ang, d=1, W=84, H=44, fs=21):
    return f'<g transform="scale({ETI_SC})">{etiqueta(ang, d, W=W * ETI_W, H=H, label=ETI_LABEL, fs=fs)}</g>'

# plaquinha do Joelho: 'EU AVISEI' maior para ler no celular
ART['joelhoPlaca'] = (ART['joelhoPlaca']
    .replace('<rect x="-88" y="-326" width="176" height="62"', '<rect x="-132" y="-338" width="264" height="78"')
    .replace('<text x="0" y="-285" text-anchor="middle" font-family="Sora, Arial, sans-serif" font-size="26" font-weight="800" fill="#EE3B2E">ME DEMITO',
             '<text x="0" y="-284" text-anchor="middle" font-family="Sora" font-size="40" letter-spacing="-0.8" font-weight="800" fill="#EE3B2E">EU AVISEI'))
assert 'EU AVISEI' in ART['joelhoPlaca']

OFF = 0.25          # narração começa em t = OFF (tempos abaixo em v = tempo do arquivo da narração)
FECHO = 45.30       # logo grande entra depois de 'diminui'
CTA2 = 45.70        # CTA do app (arquivo separado, 6,03 s)
DUR = OFF + CTA2 + 6.10 + 1.90

CENAS = [('s1', -1.0, 8.95, 'A'), ('s2', 8.95, 18.10, 'L'), ('s3', 18.10, 28.62, 'A'),
         ('s4', 28.62, 37.85, 'L'), ('s5', 37.85, FECHO, 'A'), ('fecho', FECHO, 99, 'A')]
WIPE_C = (180, 352)
BTN, BTN_TXT = AMARELO_C, NOITE     # botão do fecho na paleta verde


def k(t):
    return t - OFF


# ------------------------------------------------------------------ peças
def card(x, y, w, h, titulo, size=21, sw=3):
    s = rrect(x, y, w, h, 22, BRANCO, NOITE, sw, (6, 7))
    s += text(x + w / 2, y + 36, titulo, size, 800, AZUL, 'middle', -0.04)
    return s


def tag(x, y, label, p, fill=BRANCO, size=13, color=AZUL, pulse=1.0):
    if p <= 0: return ''
    pl, _ = pill(0, 0, label, size, fill, color, 800, 2.5, (3, 4))
    return grp(pl, x, y, B(p) * pulse)


def palco(cx, cy, r, sc):
    if sc <= 0: return ''
    s = f'<circle cx="{cx + 8:.2f}" cy="{cy + 9:.2f}" r="{r}" fill="{NOITE}"/><circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r}" fill="{CREME}" stroke="{NOITE}" stroke-width="4"/>'
    return grp(s, 0, 0, sc, ox=cx, oy=cy)


def painel(x, y, w, h, inner, fill=BOX_AM, cid=None):
    cid = cid or f'pn{int(x)}{int(y)}'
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


def balao_fala(x, y, w, h, tail, inner, sc=1.0, ox=None, oy=None):
    """balão de fala com rabinho até tail=(x,y)."""
    if sc <= 0.001: return ''
    tx, ty = tail
    bx = cl(tx, x + 22, x + w - 22)
    s = f'<path d="M {bx - 12:.2f} {y + h - 2:.2f} L {tx:.2f} {ty:.2f} L {bx + 12:.2f} {y + h - 2:.2f} Z" fill="{NOITE}" transform="translate(4 5)"/>'
    s += f'<rect x="{x + 4:.2f}" y="{y + 5:.2f}" width="{w}" height="{h}" rx="{min(h / 2, 20):.2f}" fill="{NOITE}"/>'
    s += f'<rect x="{x:.2f}" y="{y:.2f}" width="{w}" height="{h}" rx="{min(h / 2, 20):.2f}" fill="{BRANCO}" stroke="{NOITE}" stroke-width="3"/>'
    s += f'<path d="M {bx - 12:.2f} {y + h - 1.5:.2f} L {tx:.2f} {ty:.2f} L {bx + 12:.2f} {y + h - 1.5:.2f}" fill="{BRANCO}" stroke="{NOITE}" stroke-width="3" stroke-linejoin="round"/>'
    s += f'<rect x="{bx - 10.5:.2f}" y="{y + h - 4:.2f}" width="21" height="4" fill="{BRANCO}"/>'
    s += inner
    return grp(s, 0, 0, sc, ox=ox if ox is not None else tx, oy=oy if oy is not None else ty)


def nuvem(cx, cy, w, h, dots, inner, sc=1.0):
    """balão de pensamento (nuvem) com bolinhas até dots=[(x,y,r)]."""
    if sc <= 0.001: return ''
    bumps = []
    n = 7
    for i in range(n):
        a = 2 * math.pi * i / n
        bumps.append((cx + math.cos(a) * w * 0.40, cy + math.sin(a) * h * 0.36, h * 0.36))
    sh = ''.join(f'<circle cx="{x + 4:.2f}" cy="{y + 5:.2f}" r="{r:.2f}" fill="{NOITE}"/>' for x, y, r in bumps)
    sh += f'<ellipse cx="{cx + 4:.2f}" cy="{cy + 5:.2f}" rx="{w * 0.44:.2f}" ry="{h * 0.40:.2f}" fill="{NOITE}"/>'
    ol = ''.join(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{BRANCO}" stroke="{NOITE}" stroke-width="6"/>' for x, y, r in bumps)
    fi = ''.join(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{BRANCO}"/>' for x, y, r in bumps)
    fi += f'<ellipse cx="{cx:.2f}" cy="{cy:.2f}" rx="{w * 0.44:.2f}" ry="{h * 0.40:.2f}" fill="{BRANCO}"/>'
    s = sh + ol + fi
    for x, y, r in dots:
        s += f'<circle cx="{x + 2:.2f}" cy="{y + 3:.2f}" r="{r}" fill="{NOITE}"/><circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{BRANCO}" stroke="{NOITE}" stroke-width="2.6"/>'
    s += inner
    return grp(s, 0, 0, sc, ox=cx, oy=cy + h * 0.4)


# ------------------------------------------------------------------ boneco do app correndo (vista lateral)
AZ, AMA, SHORT, CAB, FAIXA, SOLA = '#2547B5', '#F6DD2B', '#2F6BEA', '#8A4B24', '#FF6B2C', '#FF6B2C'
COXA, CANELA = 60, 58
HIP_Y = -110
DY_CORPO = HIP_Y + 96


def _ik(hx, hy, ax, ay, l1=COXA, l2=CANELA):
    dx, dy = ax - hx, ay - hy
    d = max(1e-3, min(math.hypot(dx, dy), l1 + l2 - 0.4))
    base = math.atan2(dy, dx)
    a = math.acos(cl((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1))
    ang = base - a
    kx, ky = hx + l1 * math.cos(ang), hy + l1 * math.sin(ang)
    b = math.atan2(ay - ky, ax - kx)
    return (kx, ky), (kx + l2 * math.cos(b), ky + l2 * math.sin(b))


def _pe(p, Lland, Lpush, duty, lift, heel):
    if p < duty:
        s_ = p / duty
        x = Lland - (Lland + Lpush) * s_
        rot = lerp(-heel, 0, IO(cl(s_ / 0.35))) + 24 * IO(cl((s_ - 0.7) / 0.3))
        return x, 0.0, rot
    s_ = (p - duty) / (1 - duty)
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


MARA_PELE, MARA_PELE2, MARA_CAB = '#B9784E', '#A3663F', '#6B3A1E'


def _cabeca(cara='feliz', suor=0.0, gordo=False, v=0.0, mara=False):
    pele, cab, faixa = (MARA_PELE, MARA_CAB, AMA) if mara else (PELE, CAB, FAIXA)
    s = ''
    if mara:
        # rabo de cavalo balançando atrás da cabeça
        sw = 8 * math.sin(v * 2 * math.pi * 1.6)
        s += (f'<path d="M -30 -268 Q -78 {-262 + sw:.2f} -86 {-222 + sw * 1.4:.2f} Q -62 {-236 + sw:.2f} -40 -246 Z" fill="{cab}" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>'
              f'<circle cx="-40" cy="-262" r="7" fill="{FAIXA}" stroke="{AZ}" stroke-width="3"/>')
    s += (f'<circle cx="0" cy="-240" r="{54 if gordo else 50}" fill="{pele}" stroke="{AZ}" stroke-width="4"/>'
         f'<path d="M -49 -252 C -46 -300, 46 -300, 49 -252 C 34 -270, -34 -270, -49 -252 Z" fill="{cab}" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>')
    if not gordo:
        s += f'<path d="M -49 -258 Q 0 -280 49 -258 L 48 -246 Q 0 -266 -48 -246 Z" fill="{faixa}" stroke="{AZ}" stroke-width="3.4" stroke-linejoin="round"/>'
    s += (
         f'<circle cx="-28" cy="-224" r="8" fill="rgba(232,96,80,0.38)"/><circle cx="28" cy="-224" r="8" fill="rgba(232,96,80,0.38)"/>')
    if cara == 'feliz':
        s += (f'<path d="M -22 -238 Q -15 -247 -8 -238" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
              f'<path d="M 8 -238 Q 15 -247 22 -238" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
              f'<path d="M -15 -224 Q 0 -204 15 -224 Z" fill="{AZ}" stroke="{AZ}" stroke-width="3" stroke-linejoin="round"/>'
              f'<path d="M -10 -222 L 10 -222" stroke="#fff" stroke-width="4"/>')
    elif cara == 'cansado':
        # olhos apertados e boca aberta puxando ar
        s += (f'<path d="M -23 -246 L -10 -240 L -23 -234" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
              f'<path d="M 23 -246 L 10 -240 L 23 -234" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
              f'<ellipse cx="0" cy="-214" rx="9" ry="11" fill="{AZ}"/>')
    elif cara == 'firme':
        s += (f'<circle cx="-15" cy="-240" r="5" fill="{AZ}"/><circle cx="15" cy="-240" r="5" fill="{AZ}"/>'
              f'<path d="M -12 -220 Q 0 -212 12 -220" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round"/>')
    if suor > 0:
        s += (f'<g opacity="{cl(suor):.3f}"><path d="M 46 -272 Q 53 -258 46 -253 Q 39 -258 46 -272 Z" fill="#8CCBEF" stroke="{AZ}" stroke-width="2.6" stroke-linejoin="round"/>'
              f'<path d="M -52 -262 Q -46 -250 -52 -246 Q -58 -250 -52 -262 Z" fill="#8CCBEF" stroke="{AZ}" stroke-width="2.6" stroke-linejoin="round"/></g>')
    if gordo and FONES:
        s += f'<g transform="translate(0 -240)">{fones(54)}{notinhas(54, v)}</g>'
    return s


class Passada:
    """ciclo de corrida com fase integrada no tempo (cadência pode mudar sem pulo)."""
    def __init__(self, v0, v1, params):
        self.v0, self.params, self.dt = v0, params, 0.002
        n = int((v1 - v0) / self.dt) + 2
        ph, g, x = [0.0], [0.0], [0.0]
        for i in range(1, n):
            P = params(v0 + (i - 0.5) * self.dt)
            ph.append(ph[-1] + self.dt * P['k'] / P['T'])
            g.append(g[-1] + self.dt * P['k'])
            x.append(x[-1] + self.dt * P['k'] * P['vel'])   # distância percorrida (unidades do desenho)
        self.ph, self.g, self.x = ph, g, x

    def _i(self, arr, v):
        i = (v - self.v0) / self.dt
        i0 = int(cl(i, 0, len(arr) - 2))
        return arr[i0] + (arr[i0 + 1] - arr[i0]) * cl(i - i0)

    def tempo(self, v): return self._i(self.g, v)
    def fase(self, v): return self._i(self.ph, v)
    def dist(self, v): return self._i(self.x, v)

    def pousos(self, v0, v1):
        out, v, prev = [], v0, self.fase(v0)
        while v < v1:
            v += 0.004
            cur = self.fase(v)
            for off in (0.0, 0.5):
                if math.floor(cur + off) > math.floor(prev + off): out.append(v)
            prev = cur
        return out


def boneco(pas, v, cara='feliz', camisa=None, suor=0.0, gordo=False, mara=False):
    """boneco no sistema do app (chão em y=0, quadril em x=0)."""
    if camisa is None: camisa = LARANJA_V if gordo else AMA
    G = 14 if gordo else 0
    P = pas.params(v)
    T, Ll, Lp, lift, heel, vel = P['T'], P['Lland'], P['Lpush'], P['lift'], P['heel'], P['vel']
    duty = cl((Ll + Lp) / (vel * T), 0.18, 0.48)
    ph = pas.fase(v)
    pa, pb = ph % 1, (ph + 0.5) % 1
    bob = 4 * math.cos(2 * math.pi * 2 * (pa - duty / 2)) * cl(P['k'] * 3)
    hy = HIP_Y + bob
    legs = []
    for p_, hx in ((pb, -9), (pa, 10)):
        x, y, rot = _pe(p_, Ll, Lp, duty, lift, heel)
        ank = (x + hx * 0.3, -9 - y)
        kn, ank = _ik(hx, hy, *ank)
        legs.append((p_, hx, kn, ank, rot))
    s = f'<ellipse cx="6" cy="2" rx="58" ry="8" fill="{AZ}" opacity="0.14"/>'
    for i, (p_, hx, kn, ank, rot) in enumerate(legs):
        cor = (MARA_PELE2 if i == 0 else MARA_PELE) if mara else ('#E3A77C' if i == 0 else PELE)
        s += _membro([(hx, hy), kn, ank], cor)
        s += _tenis(ank[0] + 6, ank[1] + 1, rot)
        if gordo and i == 1 and ETIQUETA:
            # etiqueta de tênis novo amarrada no calcanhar, arrastando para trás
            rr = math.radians(rot)
            ax = ank[0] + 6 + (-12) * math.cos(rr) - (-4) * math.sin(rr)
            ay = ank[1] + 1 + (-12) * math.sin(rr) + (-4) * math.cos(rr)
            ang = 6 + 10 * math.sin(2 * math.pi * p_ + 1.2)
            s += f'<g transform="translate({ax:.2f} {ay:.2f})">{eti(ang, -1)}</g>'
    fa_ = cl((legs[1][3][0] + Lp) / (Ll + Lp + 1e-6))
    fb_ = cl((legs[0][3][0] + Lp) / (Ll + Lp + 1e-6))

    def braco(lado, up):
        el = ((lerp(60, 58, up) + G) * lado, lerp(-150, -160, up) + bob)
        hd = (lerp(50, 82, up) + G, lerp(-122, -186, up) + bob) if lado > 0 else (lerp(-50, -82, up) - G, lerp(-122, -186, up) + bob)
        sh = ((36 + G) * lado, -180 + bob)
        return _membro([sh, el, hd], MARA_PELE if mara else camisa, 26, 18) + f'<circle cx="{hd[0]:.2f}" cy="{hd[1]:.2f}" r="10" fill="{MARA_PELE if mara else PELE}" stroke="{AZ}" stroke-width="4"/>'
    corpo = braco(-1, IO(fa_))
    corpo += (f'<path d="M -36 {-118 + bob:.2f} L 36 {-118 + bob:.2f} L 38 {-86 + bob:.2f} L 4 {-86 + bob:.2f} L 0 {-96 + bob:.2f} L -4 {-86 + bob:.2f} L -38 {-86 + bob:.2f} Z" '
              f'fill="{SHORT}" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>')
    if gordo:
        corpo += (f'<path d="M -46 {-202 + bob:.2f} Q -80 {-150 + bob:.2f} -60 {-108 + bob:.2f} Q 4 {-90 + bob:.2f} 64 {-108 + bob:.2f} Q 86 {-154 + bob:.2f} 46 {-202 + bob:.2f} Q 0 {-216 + bob:.2f} -46 {-202 + bob:.2f} Z" fill="{camisa}" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>'
                  f'<path d="M -40 {-136 + bob:.2f} Q 6 {-118 + bob:.2f} 50 {-136 + bob:.2f}" stroke="#B5502A" stroke-width="3" fill="none" stroke-linecap="round" opacity=".55"/>'
                  f'<ellipse cx="6" cy="{-124 + bob:.2f}" rx="3" ry="4" fill="#B5502A" opacity=".6"/>')
    elif mara:
        # roupa oficial da Maratonista (igual à arte 'verde'): top verde curto, barriga de fora e três medalhas
        corpo += f'<rect x="-32" y="{-178 + bob:.2f}" width="64" height="68" rx="18" fill="{MARA_PELE}" stroke="{AZ}" stroke-width="4"/>'
        corpo += f'<path d="M -10 {-150 + bob:.2f} l 0 10 M 10 {-150 + bob:.2f} l 0 10 M -10 {-132 + bob:.2f} l 0 10 M 10 {-132 + bob:.2f} l 0 10" stroke="{AZ}" stroke-width="3" stroke-linecap="round" opacity="0.55"/>'
        corpo += f'<rect x="-40" y="{-206 + bob:.2f}" width="80" height="42" rx="18" fill="#22B35E" stroke="{AZ}" stroke-width="4"/>'
        sw = 3 * math.sin(2 * math.pi * 2 * pa + 0.8)
        for cx_, cy_, rib in ((-22, -170, '#EE3B2E'), (22, -170, '#2F6BEA'), (0, -162, '#FF6B2C')):
            mx, my = cx_ + sw, cy_ + bob
            corpo += (f'<path d="M {cx_ - 10} {-208 + bob:.2f} L {mx:.2f} {my - 8:.2f} L {cx_ + 10} {-208 + bob:.2f}" fill="none" stroke="{rib}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
                      f'<circle cx="{mx:.2f}" cy="{my:.2f}" r="11" fill="#F6C431" stroke="{AZ}" stroke-width="3.2"/>'
                      f'<circle cx="{mx:.2f}" cy="{my:.2f}" r="4.5" fill="none" stroke="#D99A12" stroke-width="2"/>')
    else:
        corpo += f'<rect x="-40" y="{-202 + bob:.2f}" width="80" height="90" rx="30" fill="{camisa}" stroke="{AZ}" stroke-width="4"/>'
    if not gordo and not mara: corpo += f'<rect x="-18" y="{-172 + bob:.2f}" width="36" height="26" rx="5" fill="#FFFDF8" stroke="{AZ}" stroke-width="3"/>'
    if not gordo and not mara: corpo += f'<path d="M -10 {-162 + bob:.2f} L 10 {-162 + bob:.2f} M -10 {-155 + bob:.2f} L 4 {-155 + bob:.2f}" stroke="{AZ}" stroke-width="2.6" stroke-linecap="round"/>'
    corpo += braco(1, IO(fb_))
    corpo += f'<g transform="translate(0 {bob * 1.15:.2f}) rotate({2.5 * math.sin(2 * math.pi * 2 * pa):.2f} 0 -200)">{_cabeca(cara, suor, gordo, v, mara)}</g>'
    s += f'<g transform="rotate(4 0 {hy:.2f}) translate(0 {DY_CORPO})">{corpo}</g>'
    return s


def chao_corre(x0, x1, y, desloc, op=1.0, col=AZUL, sp=30):
    """tracinhos do chão andando para trás; desloc = quanto o chão já andou (px)."""
    if op <= 0: return ''
    off = desloc % sp
    s = f'<path d="M {x0} {y} L {x1} {y}" stroke="{col}" stroke-width="3" stroke-linecap="round" opacity="{0.45 * op:.3f}"/>'
    x = x1 + sp - off
    while x > x0 - sp:
        a, b = max(x, x0 + 4), min(x + 12, x1 - 4)
        if b > a:
            s += f'<path d="M {a:.2f} {y + 8} L {b:.2f} {y + 8}" stroke="{col}" stroke-width="2.6" stroke-linecap="round" opacity="{0.28 * op:.3f}"/>'
        x -= sp
    return s


def corredor(pas, v, x, gy, sc, **kw):
    return f'<g transform="translate({x:.2f} {gy:.2f}) scale({sc})">{boneco(pas, v, **kw)}</g>'


def risco(x0, x1, y, p, col=VERMELHO, sw=3.4):
    if p <= 0: return ''
    xe = lerp(x0, x1, E(p))
    return f'<path d="M {x0:.2f} {y:.2f} L {xe:.2f} {y:.2f}" stroke="{col}" stroke-width="{sw}" stroke-linecap="round"/>'


def festa_cheinho(t, v, w=124, h=140):
    """arte 'festa' com fones, notinhas e a etiqueta grande do tênis novo."""
    vb, inner = smil.inner(ART['festa'], t)
    inner = re.sub(r'<path d="M 65\.0 -14 l 14 -14"[^>]*/>', '', inner)
    inner = re.sub(r'<rect x="75\.0" y="-42"[^>]*/>', '', inner)
    cab = f'<g transform="translate(130 314) scale(1.08) translate(0 -232)">{fones(52)}{notinhas(52, v, sobe=1.1)}</g>'
    eti_ = f'<g transform="translate(186 302)">{eti(-26 + 5 * math.sin(v * 3.1), 1, W=88, H=46, fs=22)}</g>' if ETIQUETA else ''
    return (f'<svg x="0" y="0" width="{w}" height="{h}" viewBox="{vb}" '
            f'preserveAspectRatio="xMidYMax meet" overflow="visible">{inner}{eti_}{cab}</svg>')


# ------------------------------------------------------------------ cena 1: gancho (amigo fala do pace, você finge que entende)
def cena1(t, v):
    s = ''
    s += title(180, 92, [[('O', CREME), ('que', CREME), ('é', CREME)], [('pace?', AMARELO_C)]], 32, v, -0.15, 0.10, lh=1.12)
    cx, cy, r = 180, 398, 120
    s += palco(cx, cy, r, B(seg(v, 0.05, 0.5)))
    gy = 474
    # amigo sabichão (corredor de amarelo) e você (o cheinho, que não sabe de nada)
    pa = seg(v, 0.25, 0.5)
    if pa > 0:
        g = art('anda', 0, 0, 134, 147, t)
        s += grp(g, 56, gy - 147, B(pa), ox=67, oy=147)
    pv = seg(v, 0.40, 0.5)
    if pv > 0:
        # você: aceno de cabeça no 'concorda' e tremidinha no 'pace de quê'
        nod = 0
        if 5.05 < v < 6.15: nod = 0.05 * max(0, math.sin((v - 5.05) * math.pi * 3.6))
        jit = math.sin(v * 60) * 1.2 * seg(v, 7.25, 0.1) * (1 - seg(v, 7.6, 0.4))
        g = festa_cheinho(t, v)
        s += f'<g transform="translate({174 + jit:.2f} {gy - 140:.2f}) translate(62 140) scale({B(pv):.4f} {B(pv) * (1 - nod):.4f}) translate(-62 -140)">{g}</g>'
    # fala do amigo: 'Fiz 5 km num pace de 6.' com 'pace de 6' marcado
    pf = seg(v, 0.55, 0.45)
    pout = seg(v, 6.75, 0.35)
    if pf > 0 and pout < 1:
        bx, by, bw, bh = 40, 196, 176, 62
        inner = words_line(bx + bw / 2, by + 26, [('Fiz', AZUL), ('5', AZUL), ('km', AZUL), ('num', AZUL)], 16, 800, -0.03,
                           [seg(v, 0.6, .3), seg(v, 1.6, .3), seg(v, 2.0, .3), seg(v, 2.55, .3)])
        hl = E(seg(v, 3.05, 0.35))
        tw2 = tw('pace de 6.', 16, 800, -0.03)
        if hl > 0:
            inner += f'<rect x="{bx + bw / 2 - tw2 / 2 - 5:.2f}" y="{by + 33:.2f}" width="{(tw2 + 10) * hl:.2f}" height="21" rx="5" fill="{AMARELO_C}"/>'
        inner += words_line(bx + bw / 2, by + 49, [('pace', AZUL), ('de', AZUL), ('6.', AZUL)], 16, 800, -0.03,
                            [seg(v, 2.8, .3), seg(v, 3.05, .3), seg(v, 3.3, .3)])
        s += grp(balao_fala(bx, by, bw, bh, (124, 316), inner, B(pf)), 0, -10 * E(pout), op=1 - pout)
    # 'Aham, claro.' no 'concorda'
    pc = seg(v, 5.05, 0.4)
    pco = seg(v, 6.95, 0.3)
    if pc > 0 and pco < 1:
        pl, _ = pill(0, 0, 'Aham, claro.', 13, AMARELO_C, NOITE, 800, 2.5, (3, 4), padx=14, h=30)
        s += grp(pl, 238, 310, B(pc), op=1 - pco)
    # pensamento: 'Pace de quê, meu Deus?'
    pn = seg(v, 7.05, 0.45)
    if pn > 0:
        inner = text(212, 240, 'Pace de quê,', 16, 800, AZUL, 'middle', -0.03, op=cl(seg(v, 7.25, .3) * 1.6))
        inner += text(212, 262, 'meu Deus?', 16, 800, AZUL, 'middle', -0.03, op=cl(seg(v, 7.95, .3) * 1.6))
        s += nuvem(212, 249, 176, 84, [(232, 302, 7), (240, 320, 4.5)], inner, B(pn))
        # pontos de interrogação saltando
        for i, (qx, qy, d) in enumerate(((116, 262, 0.0), (296, 212, 0.18), (300, 302, 0.34))):
            q = seg(v, 7.3 + d, 0.4)
            if q > 0:
                bob = 3 * math.sin((v - 7.3) * 5 + i)
                s += grp(text(0, 0, '?', 26, 800, AMARELO_C, 'middle', 0), qx, qy + bob, B(q), rot=(-12 + 12 * i))
    return s


# ------------------------------------------------------------------ cena 2: o que é pace (cronômetro de 1 km) e o que não é
def _p2(v):
    return dict(k=1, T=0.72, Lland=30, Lpush=44, lift=44, heel=8, vel=300)


PAS2 = Passada(8.0, 19.0, _p2)
SC2 = 0.40
CRONO_A, CRONO_B = 9.95, 12.30       # 0:00 até 6:00 (acelerado)


def cronometro(cx, cy, r, prog, label):
    s = f'<circle cx="{cx + 4}" cy="{cy + 5}" r="{r}" fill="{NOITE}"/>'
    s += f'<rect x="{cx - 7}" y="{cy - r - 11}" width="14" height="9" rx="3" fill="{AZUL}" stroke="{NOITE}" stroke-width="2.4"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{CREME}" stroke="{NOITE}" stroke-width="3.2"/>'
    rr = r - 6
    if prog > 0:
        a1 = math.radians(360 * min(prog, 0.9999) - 90)
        x1, y1 = cx + rr * math.cos(a1), cy + rr * math.sin(a1)
        s += f'<path d="M {cx} {cy - rr} A {rr} {rr} 0 {1 if prog > 0.5 else 0} 1 {x1:.2f} {y1:.2f}" fill="none" stroke="{LARANJA}" stroke-width="5" stroke-linecap="round"/>'
    s += text(cx, cy + 6, label, 17, 800, AZUL, 'middle', -0.04)
    return s


def bandeira(x, gy, label, op=1.0):
    s = f'<path d="M {x:.2f} {gy:.2f} L {x:.2f} {gy - 62:.2f}" stroke="{NOITE}" stroke-width="3" stroke-linecap="round"/>'
    s += f'<path d="M {x:.2f} {gy - 62:.2f} L {x + 40:.2f} {gy - 62:.2f} L {x + 34:.2f} {gy - 52:.2f} L {x + 40:.2f} {gy - 42:.2f} L {x:.2f} {gy - 42:.2f} Z" fill="{LARANJA}" stroke="{NOITE}" stroke-width="2.6" stroke-linejoin="round"/>'
    s += text(x + 17, gy - 47.5, label, 10.5, 800, '#FFFFFF', 'middle', -0.02)
    return f'<g opacity="{op:.3f}">{s}</g>'


def tenis_icone(cx, cy, sc=1.0):
    s = (f'<path d="M -22 -2 Q -22 -14 -12 -14 L -2 -14 Q 6 -2 22 2 Q 30 4 30 10 L 30 14 L -22 14 Z" fill="{BRANCO}" stroke="{AZUL}" stroke-width="3" stroke-linejoin="round"/>'
         f'<path d="M -22 9 L 30 9" stroke="{LARANJA_V}" stroke-width="3.4"/>'
         f'<path d="M -6 -9 l 6 3 M -3 -13 l 6 3" stroke="{AZUL}" stroke-width="2.2" stroke-linecap="round"/>')
    return f'<g transform="translate({cx:.2f} {cy:.2f}) scale({sc})">{s}</g>'


def app_icone(cx, cy, sc=1.0):
    s = (f'<rect x="-14" y="-22" width="28" height="44" rx="6" fill="{BRANCO}" stroke="{AZUL}" stroke-width="3"/>'
         f'<rect x="-9" y="-14" width="8" height="8" rx="2.4" fill="{LARANJA_V}"/><rect x="1" y="-14" width="8" height="8" rx="2.4" fill="{AMARELO}"/>'
         f'<rect x="-9" y="-3" width="8" height="8" rx="2.4" fill="{VERDE}"/><rect x="1" y="-3" width="8" height="8" rx="2.4" fill="{AZUL}"/>'
         f'<path d="M -4 16 L 4 16" stroke="{AZUL}" stroke-width="2.4" stroke-linecap="round"/>')
    return f'<g transform="translate({cx:.2f} {cy:.2f}) scale({sc})">{s}</g>'


def cena2(t, v):
    s = card(CX, CY, CW, CH, 'Pace')
    gy, rx = 414, 128
    sw = IO(seg(v, 15.35, 0.5))        # troca do painel: some o corredor, entram o tênis e o app
    a = ''
    velpx = 300 * SC2
    desloc = PAS2.dist(v) * SC2
    a += chao_corre(PX + 12, PX + PW - 12, gy, desloc, cl(seg(v, 9.1, 0.4) * 2))
    pc = seg(v, 9.20, 0.5)
    # bandeira '1 km' chega no corredor quando o cronômetro bate 6:00
    xf = rx + 16 + (CRONO_B - v) * velpx * 1.06
    if PX - 60 < xf < PX + PW + 10:
        a += bandeira(xf, gy, '1 km')
    if pc > 0:
        a += grp(corredor(PAS2, v, rx, gy, SC2), 0, 0, B(pc), ox=rx, oy=gy)
    # cronômetro
    pr = seg(v, 9.55, 0.45)
    if pr > 0:
        q = cl((v - CRONO_A) / (CRONO_B - CRONO_A))
        secs = int(round(360 * q))
        done = v >= CRONO_B
        pop = 1 + 0.10 * math.exp(-(v - CRONO_B) * 8) if done else 1
        a += grp(cronometro(250, 306, 30, q, f'{secs // 60}:{secs % 60:02d}'), 0, 0, B(pr) * pop, ox=250, oy=306)
    pt = seg(v, 13.70, 0.45)
    if pt > 0:
        pl, _ = pill(0, 0, '6 min/km', 13, AMARELO_C, NOITE, 800, 2.5, (3, 4), padx=13, h=30)
        a += grp(pl, 250, 360, B(pt))
    inner = grp(a, -250 * sw, 0) if sw < 1 else ''
    # o que pace não é
    if sw > 0:
        b = ''
        for i, (y, lab, ic, tr, tb) in enumerate(((310, 'marca de tênis', tenis_icone, 16.10, 16.30),
                                                   (386, 'nome de app', app_icone, 17.20, 17.40))):
            pi = seg(v, 15.55 + 0.30 * i, 0.45)
            if pi <= 0: continue
            row = ic(94, y, 0.86)
            row += text(136, y + 5, lab, 14, 800, AZUL, 'start', -0.03)
            w_ = tw(lab, 14, 800, -0.03)
            row += risco(132, 140 + w_, y, seg(v, tr, 0.35))
            row += grp(badge(0, 0, False, 13, 3), 272, y, B(seg(v, tb, 0.4)))
            b += grp(row, 0, 14 * (1 - E(pi)), op=cl(pi * 1.8))
        inner += grp(b, 250 * (1 - sw), 0)
    s += painel(PX, PY, PW, PH, inner)
    s += linha_txt(CY + CH - 37, 'Tempo para correr', v, 9.85)
    s += linha_txt(CY + CH - 18, '1 quilômetro.', v, 11.25)
    return s


# ------------------------------------------------------------------ cena 3: a pegadinha (número menor ganha)
RACE0 = 22.40
SC3 = 0.22
START_X, FIN_X = 172, 268


def _pA(v):
    k_ = seg(v, RACE0, 0.12)
    return dict(k=k_, T=0.60, Lland=34, Lpush=50, lift=50, heel=8, vel=420)


def _pB(v):
    k_ = seg(v, RACE0, 0.12)
    return dict(k=k_, T=0.80, Lland=26, Lpush=36, lift=34, heel=6, vel=260)


PA3 = Passada(18.0, 29.0, _pA)
PB3 = Passada(18.0, 29.0, _pB)
FIM_A = next(v for v in [18 + i * 0.002 for i in range(5500)] if START_X + PA3.dist(v) * SC3 >= FIN_X)
FIM_B = next(v for v in [18 + i * 0.002 for i in range(5500)] if START_X + PB3.dist(v) * SC3 >= FIN_X)


def boletim(cx, cy, v):
    s = rrect(-66, -74, 132, 148, 10, BRANCO, AZUL, 2.6, (4, 5))
    s += text(0, -50, 'BOLETIM', 11, 800, AZUL, 'middle', 0.12)
    s += f'<path d="M -48 -38 L 48 -38" stroke="{AZUL}" stroke-width="2" opacity=".5"/>'
    s += text(-48, -16, 'Pace', 13, 700, AZUL, 'start', -0.02)
    s += f'<path d="M -48 -6 L 48 -6" stroke="{AZUL}" stroke-width="1.6" opacity=".25"/>'
    p5 = seg(v, 26.90, 0.35)
    if p5 > 0:
        s += grp(text(0, 0, '5', 54, 800, VERMELHO, 'middle', -0.04), 6, 52, 1 + 0.6 * (1 - E(p5)), op=cl(p5 * 2), ox=0, oy=-18)
    pc = seg(v, 27.95, 0.40)
    if pc > 0:
        L = 2 * math.pi * 34
        s += (f'<circle cx="6" cy="34" r="34" fill="none" stroke="{VERDE}" stroke-width="4.5" stroke-linecap="round" '
              f'stroke-dasharray="{L * E(pc):.2f} {L:.2f}" transform="rotate(-100 6 34)"/>')
    return grp(s, cx, cy, rot=-3)


def cena3(t, v):
    s = card(CX, CY, CW, CH, 'A pegadinha')
    sw = IO(seg(v, 24.85, 0.5))
    a = ''
    lanes = ((334, PA3, '5 min/km', FIM_A), (424, PB3, '7 min/km', FIM_B))
    for i, (gy, pas, lab, fim) in enumerate(lanes):
        po = seg(v, 18.85 + 0.15 * i, 0.4)
        if po <= 0: continue
        a += f'<path d="M {PX + 10} {gy} L {PX + PW - 10} {gy}" stroke="{AZUL}" stroke-width="3" stroke-linecap="round" opacity="{0.45 * cl(po * 2):.3f}"/>'
        x = START_X + pas.dist(v) * SC3
        a += grp(corredor(pas, v, x, gy, SC3, gordo=(i == 1)), 0, 0, B(po), ox=x, oy=gy)
        pl_p = seg(v, 20.55 + 0.25 * i, 0.4)
        if pl_p > 0:
            hi = 1 + (0.10 * math.exp(-(v - 22.1) * 5) if (i == 0 and v > 22.1) else 0)
            fill = AMARELO_C if i == 0 else BRANCO
            pl, _ = pill(0, 0, lab, 12, fill, NOITE if i == 0 else AZUL, 800, 2.4, (3, 4), padx=11, h=27)
            a += grp(pl, 106, gy - 48, B(pl_p) * hi)
        if v > fim and i == 0:
            a += grp(badge(0, 0, True, 12, 3), 106, gy - 20, B(seg(v, fim, 0.4)))
    # linha de chegada xadrez
    pf = seg(v, 19.2, 0.4)
    if pf > 0:
        ch = ''
        for j in range(18):
            yy = 268 + j * 10
            ch += f'<rect x="{FIN_X + (0 if j % 2 else 5)}" y="{yy}" width="5" height="10" fill="{NOITE}"/>'
        a += f'<g opacity="{0.8 * cl(pf * 2):.3f}"><rect x="{FIN_X}" y="268" width="10" height="180" fill="{BRANCO}"/>{ch}</g>'
    inner = grp(a, -250 * sw, 0) if sw < 1 else ''
    if sw > 0:
        b = boletim(160, 354, v)
        inner += grp(b, 250 * (1 - sw), 0)
    s += painel(PX, PY, PW, PH, inner)
    pb = seg(v, 28.00, 0.4)
    if pb > 0:
        pl, _ = pill(0, 0, 'aqui é bom!', 12, AMARELO_C, NOITE, 800, 2.5, (3, 4), padx=11, h=28)
        s += grp(pl, 248, PY + 34, B(pb), rot=-6)
    s += linha_txt(CY + CH - 37, 'Número menor,', v, 20.65)
    s += linha_txt(CY + CH - 18, 'mais rápido.', v, 21.15)
    return s


# ------------------------------------------------------------------ cena 4: o erro (acompanhar o pace do amigo)
SC4 = 0.34
CANSA = 34.70          # 'No segundo...'
DASH = 35.05           # amigo dispara e some
FREEZE = 36.40         # 'Deus': quadro congela e o Joelho aparece


def _pAm(v):
    return dict(k=1 - 0.9 * seg(v, FREEZE, 0.2), T=0.70, Lland=32, Lpush=46, lift=46, heel=8, vel=300)


def _pVc(v):
    q = IO(seg(v, CANSA, 0.9))
    return dict(k=1 - 0.9 * seg(v, FREEZE, 0.2), T=lerp(0.70, 0.86, q), Lland=lerp(32, 22, q), Lpush=lerp(46, 32, q),
                lift=lerp(46, 26, q), heel=lerp(8, 4, q), vel=lerp(300, 200, q))


PAM = Passada(28.0, 38.5, _pAm)
PVC = Passada(28.0, 38.5, _pVc)


def cena4(t, v):
    s = card(CX, CY, CW, CH, 'O erro')
    gy = 420
    a = ''
    desloc = PAM.dist(v) * SC4          # câmera acompanha o ritmo do amigo
    a += chao_corre(PX + 12, PX + PW - 12, gy, desloc)
    # você fica para trás: deriva = (vel do amigo - sua vel) integrada
    xv = 150 - (PAM.dist(v) - PVC.dist(v)) * SC4
    # amigo: corre junto e depois dispara
    pd = seg(v, DASH, 0.55)
    xa = 222 + 150 * (pd ** 2)
    po = seg(v, 28.75, 0.45)
    if xa < PX + PW + 40:
        if pd > 0.05:
            for j in range(3):
                yy = gy - 70 + j * 16
                a += f'<path d="M {xa - 34 - j * 6:.2f} {yy:.2f} l -{18 + 10 * pd:.2f} 0" stroke="{AZUL}" stroke-width="3" stroke-linecap="round" opacity="{0.6 * cl(pd * 3):.3f}"/>'
        a += grp(corredor(PAM, v, xa, gy, SC4), 0, 0, B(po), ox=xa, oy=gy)
    cansado = seg(v, CANSA + 0.3, 0.2)
    cara = 'cansado' if cansado > 0.5 else ('firme' if v > 32.3 else 'feliz')
    a += grp(corredor(PVC, v, xv, gy, SC4, gordo=True, cara=cara, suor=seg(v, CANSA + 0.6, 0.4)), 0, 0, B(seg(v, 28.9, 0.45)), ox=xv, oy=gy)
    # quadro congela: véu creme por cima
    fz = seg(v, FREEZE, 0.25)
    if fz > 0:
        a += f'<rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" fill="{BOX_AM}" opacity="{0.55 * fz:.3f}"/>'
    inner = a
    # Joelho com a plaquinha 'Eu avisei.'
    pj = seg(v, FREEZE + 0.05, 0.55)
    if pj > 0:
        g = art('joelhoPlaca', 0, 0, 122, 134, t)
        inner += grp(g, 174, gy + 24 - 134 + 40 * (1 - E(pj)), spring(pj) if pj < 1 else 1, ox=61, oy=134)
    s += painel(PX, PY, PW, PH, inner, cid='pn4')
    # etiquetas
    pk1 = seg(v, 32.30, 0.4)
    k2 = seg(v, CANSA, 0.3)
    if pk1 > 0:
        lab = 'km 2' if k2 > 0.5 else 'km 1'
        fl = 1 - 2 * k2 if k2 < 0.5 else 2 * k2 - 1
        pl, _ = pill(0, 0, lab, 13, BRANCO, AZUL, 800, 2.5, (3, 4), padx=12, h=29)
        s += f'<g transform="translate(258 {PY + 26}) scale({max(abs(fl), 0.03) * B(pk1):.4f} {B(pk1):.4f})">{pl}</g>'
    pat = seg(v, 33.75, 0.4)
    pat_o = seg(v, CANSA, 0.25)
    if pat > 0 and pat_o < 1:
        pl, _ = pill(0, 0, 'Sou atleta!', 13, AMARELO_C, NOITE, 800, 2.5, (3, 4), padx=12, h=29)
        s += grp(pl, 140, PY + 26, B(pat), op=1 - pat_o)
    pdz = seg(v, 35.90, 0.4)
    if pdz > 0:
        pl, _ = pill(0, 0, 'Deus, vamos negociar?', 11.5, BRANCO, AZUL, 800, 2.5, (3, 4), padx=11, h=27)
        s += grp(pl, 140, PY + 26, B(pdz))
    s += grp(badge(0, 0, False, 19, 3.5), CX + CW - 8, CY + 6, B(seg(v, 29.40, 0.45)))
    s += linha_txt(CY + CH - 37, 'Tentar acompanhar', v, 30.15)
    s += linha_txt(CY + CH - 18, 'o pace do amigo.', v, 31.20)
    return s


# ------------------------------------------------------------------ cena 5: o teste da fala
SC5 = 0.30
DIMINUI = 44.40


def _p5(v):
    f = IO(seg(v, 41.40, 0.6)) * (1 - IO(seg(v, DIMINUI, 0.7)))      # aperta o ritmo e depois diminui
    return dict(k=1, T=lerp(0.72, 0.60, f), Lland=lerp(30, 38, f), Lpush=lerp(44, 54, f), lift=lerp(44, 52, f), heel=8,
                vel=lerp(300, 380, f))


P5 = Passada(36.0, 47.5, _p5)


def cena5(t, v):
    s = card(CX, CY, CW, CH, 'Teste da fala')
    gy = 424
    a = ''
    # divisória
    a += f'<path d="M 180 {PY + 14} L 180 {PY + PH - 14}" stroke="{AZUL}" stroke-width="2.4" stroke-dasharray="2 7" stroke-linecap="round" opacity=".55"/>'
    # esquerda: conversando
    pl_ = seg(v, 38.10, 0.45)
    if pl_ > 0:
        a += f'<path d="M {PX + 12} {gy} L 170 {gy}" stroke="{AZUL}" stroke-width="3" stroke-linecap="round" opacity=".45"/>'
        g = art('tec_fala', 0, 0, 104, 114, t)
        a += grp(g, 69, gy - 114 + 2, B(pl_), ox=52, oy=114)
    # direita: só sai 'ar...'
    pr_ = seg(v, 38.30, 0.45)
    xr = 242
    if pr_ > 0:
        a += chao_corre(190, PX + PW - 12, gy, P5.dist(v) * SC5)
        cara = 'cansado' if 41.75 < v < DIMINUI + 0.45 else 'feliz'
        a += grp(corredor(P5, v, xr, gy, SC5, gordo=True, cara=cara, suor=seg(v, 41.7, 0.4) * (1 - seg(v, DIMINUI + 0.45, 0.4))), 0, 0, B(pr_), ox=xr, oy=gy)
    inner = a
    s += painel(PX, PY, PW, PH, inner, cid='pn5')
    # selos e balões
    s += grp(badge(0, 0, True, 14, 3.2), 120, PY + 24, B(seg(v, 40.95, 0.45)))
    par = seg(v, 43.70, 0.4)
    fl = seg(v, DIMINUI, 0.3)
    if par > 0:
        if fl < 0.5:
            pl, _ = pill(0, 0, 'ar…', 14, BRANCO, AZUL, 800, 2.5, (3, 4), padx=13, h=30)
        else:
            pl, _ = pill(0, 0, 'diminui', 13, AMARELO_C, NOITE, 800, 2.5, (3, 4), padx=12, h=30)
        sx = abs(1 - 2 * fl) if fl < 1 else 1
        wob = 1 + 0.05 * math.sin((v - 43.7) * 10) * (1 - fl)
        s += f'<g transform="translate(242 {PY + 26}) scale({max(sx, 0.03) * B(par) * wob:.4f} {B(par) * wob:.4f})">{pl}</g>'
    s += linha_txt(CY + CH - 37, 'Conversando: tá certo.', v, 39.15)
    s += linha_txt(CY + CH - 18, 'Só “ar…”? Diminui.', v, 43.70)
    return s


# ------------------------------------------------------------------ fecho: CTA do app com a tela do teste da fala
OPCOES = [('Dava pra conversar', 'Respiração tranquila'), ('Falava com dificuldade', 'Umas palavras por vez'),
          ('Nem dava pra falar', 'Puxado demais')]
TOQUE = CTA2 + 2.05


def celular(cx, cy, sc, t, v):
    if sc <= 0.001: return ''
    W_, H_ = 222, 228
    x0, y0 = -W_ / 2, -H_ / 2
    BZ = 4.5                                   # bezel fino
    s = rrect(x0, y0, W_, H_, 28, '#10183A', NOITE, 2, (5, 6))
    sx, sy, sw_, sh_ = x0 + BZ, y0 + BZ, W_ - 2 * BZ, H_ - 2 * BZ
    s += f'<clipPath id="cel"><rect x="{sx}" y="{sy}" width="{sw_}" height="{sh_}" rx="24"/></clipPath>'
    M = 17                                     # margem interna da tela
    tela = f'<rect x="{sx}" y="{sy}" width="{sw_}" height="{sh_}" fill="{CREME}"/>'
    tela += text(sx + M + 9, sy + 17, '9:41', 8.2, 700, AZUL, 'middle', 0)
    tela += f'<rect x="{sx + sw_ - M - 15}" y="{sy + 11}" width="14" height="6" rx="2.4" fill="{AZUL}"/>'
    tela += f'<rect x="-21" y="{sy + 8.5}" width="42" height="10" rx="5" fill="#10183A"/>'
    # eyebrow
    ew = tw('TESTE DA FALA', 6.8, 800, 0.12) + 14
    tela += f'<rect x="{sx + M}" y="{sy + 32}" width="{ew:.2f}" height="12.5" rx="6.25" fill="{AZUL}"/>'
    tela += text(sx + M + 7, sy + 40.8, 'TESTE DA FALA', 6.8, 800, CREME, 'start', 0.12)
    tela += text(sx + M, sy + 63, 'E o esforço nas', 13.5, 800, AZUL, 'start', -0.04)
    tela += text(sx + M, sy + 79, 'corridas?', 13.5, 800, AZUL, 'start', -0.04)
    oy0, oh, og = sy + 93, 30, 7
    on = v >= TOQUE
    for i, (b_, sp_) in enumerate(OPCOES):
        y = oy0 + i * (oh + og)
        pi = seg(v, CTA2 + 0.45 + 0.12 * i, 0.4)
        if pi <= 0: continue
        sel = on and i == 0
        bump = 1 + (0.05 * math.exp(-(v - TOQUE) * 9) if sel else 0)
        ox_ = sx + M
        ow = sw_ - 2 * M - 2
        o = f'<rect x="{ox_ + 2}" y="{y + 2}" width="{ow}" height="{oh}" rx="9" fill="{AZUL}"/>'
        o += f'<rect x="{ox_}" y="{y}" width="{ow}" height="{oh}" rx="9" fill="{"#FFF1C2" if sel else BRANCO}" stroke="{AZUL}" stroke-width="1.6"/>'
        o += f'<circle cx="{ox_ + 15}" cy="{y + oh / 2}" r="6" fill="{LARANJA if sel else BRANCO}" stroke="{AZUL}" stroke-width="1.8"/>'
        if sel:
            o += f'<circle cx="{ox_ + 15}" cy="{y + oh / 2}" r="2.4" fill="{BRANCO}"/>'
        o += text(ox_ + 28, y + 13.4, b_, 9, 800, AZUL, 'start', -0.02)
        o += text(ox_ + 28, y + 23.6, sp_, 7.6, 400, '#34479A', 'start', -0.01)
        tela += grp(o, 0, 8 * (1 - E(pi)), bump, op=cl(pi * 1.8), ox=0, oy=y + oh / 2)
        if sel and v - TOQUE < 0.5:
            pq = (v - TOQUE) / 0.5
            tela += f'<circle cx="{ox_ + 15}" cy="{y + oh / 2}" r="{5 + 20 * E(pq):.2f}" fill="{LARANJA}" opacity="{0.45 * (1 - pq):.3f}"/>'
    s += f'<g clip-path="url(#cel)">{tela}</g>'
    return grp(s, cx, cy, sc)


def fecho(t, v):
    s = ''
    s += logo(180, 84, 38, t=v, t0=FECHO - 0.10)
    pcel = seg(v, CTA2 - 0.05, 0.5)
    s += celular(180, 342, 0.95 * B(pcel), t, v)
    # Joelho agradecendo, espiando no canto do celular
    pj = seg(v, CTA2 + 3.50, 0.55)
    if pj > 0:
        g = art('joelho', 0, 0, 90, 112, t)
        wave_ = 4 * math.sin((v - CTA2 - 3.5) * 7) * seg(v, CTA2 + 3.9, 0.3)
        s += grp(g, 244, 346 + 30 * (1 - E(pj)), B(pj), rot=wave_, ox=45, oy=112)
        s += tag(276, 312, 'valeu!', seg(v, CTA2 + 3.85, 0.4), AMARELO_C, 12, NOITE)
    # botão 'Começar hoje'
    lw = tw('Começar hoje', 20, 800, -0.02)
    aw = 18
    bw_ = lw + 10 + aw + 60
    bt = rrect(-bw_ / 2, -25, bw_, 50, 25, BTN, NOITE, 3, (5, 6))
    x0 = -bw_ / 2 + 30
    bt += text(x0, 7.2, 'Começar hoje', 20, 800, BTN_TXT, 'start', -0.02)
    ax_ = x0 + lw + 10
    bt += (f'<path d="M {ax_:.2f} 0 L {ax_ + aw:.2f} 0 M {ax_ + aw - 6:.2f} -6 L {ax_ + aw:.2f} 0 L {ax_ + aw - 6:.2f} 6" '
           f'fill="none" stroke="{BTN_TXT}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>')
    tb = CTA2 + 4.90
    pb = seg(v, tb, 0.5)
    pulse = 1 + 0.035 * max(0, math.sin((v - tb - 0.6) * 4.2)) if v > tb + 0.6 else 1
    s += grp(bt, 180, 498, B(pb) * pulse)
    hp, _ = pill(0, 0, '@corrersemdoer', 15, BRANCO, AZUL, 800, 2.5, (3, 4), padx=18, h=34)
    s += grp(hp, 180, 558, B(seg(v, CTA2 + 5.45, 0.45)))
    return s


FUN = {'s1': cena1, 's2': cena2, 's3': cena3, 's4': cena4, 's5': cena5, 'fecho': fecho}


def mini(kind, op=1.0, dy=0.0):
    if op <= 0: return ''
    g = logo(180, 96 + dy, 23, AMARELO_C, sw=2)
    return f'<g opacity="{op:.3f}">{g}</g>'


def mini_state(v):
    pin = seg(v, 8.80, 0.45)
    pout = seg(v, FECHO - 0.35, 0.35)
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
        else:
            out.append(FUN[nome](t, v))
    out.append('</svg>')
    return ''.join(out)
