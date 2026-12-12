"""Motion 'Inclina, mas não deita' (Correr Sem Doer): os personagens falam, amarelo e azul royal intercalados (chapados).
Cada quadro é função pura do tempo t. v = tempo do vídeo sem o OFF (linha do tempo das falas em tl.py)."""
import sys, math, json, random
sys.path.insert(0, '/home/user/inc/tools')
from lib import *
import base as Bs
Bs.ETIQUETA = True
import pecas as P
from base import tag, whip, Passada, _membro, _tenis, _cabeca, _ik, _pe, AZ, AMA, HIP_Y, DY_CORPO, WIPE_C, chao_corre

AMA_F, ROYAL = '#F6DD2B', '#2F6BEA'
SHORT_N = '#1B3A9C'                 # short um tom abaixo do fundo royal, para não sumir nas cenas azuis
Bs.SHORT = SHORT_N
P.SHORT = SHORT_N
DEFS = ''
TXT = {'Y': (NOITE, ROYAL), 'Z': (CREME, AMARELO_C)}


def bg(kind):
    return f'<rect x="-10" y="-10" width="{W + 20}" height="{H + 20}" fill="{AMA_F if kind == "Y" else ROYAL}"/>'


OFF = 0.25
_TL = json.load(open('/home/user/inc/aud/tl.json'))
M, ENV = _TL['M'], _TL['env']
DUR = OFF + M['fim'] + 1.6
CENAS = [('s1', -1.0, 4.75, 'Y'), ('s2', 4.75, 11.35, 'Z'), ('s3', 11.35, 16.35, 'Y'), ('s4', 16.35, 26.40, 'Z'),
         ('s5', 26.40, 36.85, 'Y'), ('s6', 36.85, 41.75, 'Z'), ('fecho', 41.75, 999, 'Y')]
FECHO = 41.75


def k(t):
    return t - OFF


def fala(q, v):
    e = ENV.get(q)
    if not e: return 0.0
    i = int((v + OFF) * 30)
    if i < 0 or i >= len(e): return 0.0
    return cl((e[i] - 0.12) / 0.6)


# ------------------------------------------------------------------ rostos que falam: cara = 'f:olhos:boca:abertura'
_cara_ant = P.cara_extra


def rosto(olhos, boca, o):
    s = ''
    if olhos == 'arc':
        s += (f'<path d="M -22 -238 Q -15 -247 -8 -238" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
              f'<path d="M 8 -238 Q 15 -247 22 -238" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round"/>')
    elif olhos == 'wide':      # olhos arregalados (surpresa)
        s += (f'<circle cx="-15" cy="-241" r="8" fill="#fff" stroke="{AZ}" stroke-width="3"/><circle cx="15" cy="-241" r="8" fill="#fff" stroke="{AZ}" stroke-width="3"/>'
              f'<circle cx="-14" cy="-240" r="3.6" fill="{AZ}"/><circle cx="16" cy="-240" r="3.6" fill="{AZ}"/>')
    else:
        s += f'<circle cx="-15" cy="-240" r="5" fill="{AZ}"/><circle cx="15" cy="-240" r="5" fill="{AZ}"/>'
    if o > 0.1:
        if boca == 'smile':
            s += (f'<path d="M -14 -223 Q 0 {-221 + 8 + 14 * o:.2f} 14 -223 Z" fill="{AZ}" stroke="{AZ}" stroke-width="3" stroke-linejoin="round"/>'
                  f'<path d="M -9 -221 L 9 -221" stroke="#fff" stroke-width="3.4"/>')
        else:
            s += f'<ellipse cx="0" cy="-216" rx="{7 + 3 * o:.2f}" ry="{2.5 + 8 * o:.2f}" fill="{AZ}"/>'
    else:
        if boca == 'smile':
            s += f'<path d="M -12 -221 Q 0 -210 12 -221" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
        elif boca == 'frown':
            s += f'<path d="M -11 -211 Q 0 -221 11 -211" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
        elif boca == 'o':
            s += f'<ellipse cx="0" cy="-215" rx="6" ry="7" fill="{AZ}"/>'
        else:
            s += f'<path d="M -9 -216 L 9 -216" stroke="{AZ}" stroke-width="4.5" stroke-linecap="round"/>'
    return s


def _cara(cara):
    if cara.startswith('f:'):
        _, ol, bo, o = cara.split(':')
        return rosto(ol, bo, float(o))
    return _cara_ant(cara)


P.cara_extra = _cara


def cara(ol, bo, o):
    return f'f:{ol}:{bo}:{o:.3f}'


def em(x, gy, sc, inner):
    return f'<g transform="translate({x:.2f} {gy:.2f}) scale({sc:.4f})">{inner}</g>'


def sonh(v, ca, mao=0.0, curva=0.0, outra='solta', extra=''):
    return P.parado(v, ca, True, curva, mao, outra=outra, extra=extra)


def corr(v, ca, curva=0.0, extra=''):
    return P.parado(v, ca, False, curva, 0.0, outra='solta', extra=extra)


def rot_pt(x, y, a, cx, cy):
    r = math.radians(a)
    return cx + (x - cx) * math.cos(r) - (y - cy) * math.sin(r), cy + (x - cx) * math.sin(r) + (y - cy) * math.cos(r)


# ------------------------------------------------------------------ boneco correndo com o tronco que se inclina
def corre(pas, v, ca='feliz', gordo=False, tronco=4.0, agacha=0.0, duro=0.0, lean=0.0):
    """boneco do app correndo (vista lateral, olhando para a direita).
    tronco: graus de inclinação do tronco a partir do quadril. agacha: quadril mais baixo (px). duro: braços travados.
    lean: o corpo inteiro inclina a partir do pé (graus)."""
    camisa = LARANJA_V if gordo else AMA
    G = 14 if gordo else 0
    Pp = pas.params(v)
    T, Ll, Lp, lift, heel, vel = Pp['T'], Pp['Lland'], Pp['Lpush'], Pp['lift'], Pp['heel'], Pp['vel']
    duty = cl((Ll + Lp) / (vel * T), 0.18, 0.48)
    ph = pas.fase(v)
    pa, pb = ph % 1, (ph + 0.5) % 1
    bob = 4 * math.cos(2 * math.pi * 2 * (pa - duty / 2)) * cl(Pp['k'] * 3)
    hy = HIP_Y + bob + agacha
    legs = []
    for p_, hx in ((pb, -9), (pa, 10)):
        x, y, rot = _pe(p_, Ll, Lp, duty, lift, heel)
        ank = (x + hx * 0.3, -9 - y)
        kn, ank = _ik(hx, hy, *ank)
        legs.append((p_, hx, kn, ank, rot))
    s = f'<ellipse cx="6" cy="2" rx="58" ry="8" fill="{AZ}" opacity="0.14"/>'
    body = ''
    for i, (p_, hx, kn, ank, rot) in enumerate(legs):
        body += _membro([(hx, hy), kn, ank], '#E3A77C' if i == 0 else PELE)
        body += _tenis(ank[0] + 6, ank[1] + 1, rot)
        if gordo and i == 1 and Bs.ETIQUETA:
            rr = math.radians(rot)
            ax = ank[0] + 6 + (-12) * math.cos(rr) - (-4) * math.sin(rr)
            ay = ank[1] + 1 + (-12) * math.sin(rr) + (-4) * math.cos(rr)
            ang = 6 + 10 * math.sin(2 * math.pi * p_ + 1.2)
            body += f'<g transform="translate({ax:.2f} {ay:.2f})">{Bs.eti(ang, -1)}</g>'
    fa_ = cl((legs[1][3][0] + Lp) / (Ll + Lp + 1e-6))
    fb_ = cl((legs[0][3][0] + Lp) / (Ll + Lp + 1e-6))

    def braco(lado, up):
        el = ((lerp(60, 58, up) + G) * lado, lerp(-150, -160, up) + bob)
        hd = ((lerp(50, 82, up) + G) * lado, lerp(-122, -186, up) + bob)
        if duro > 0:   # braço colado no corpo, esticado para baixo
            el = (lerp(el[0], (34 + G) * lado + 8, duro), lerp(el[1], -144 + bob, duro))
            hd = (lerp(hd[0], (32 + G) * lado + 10, duro), lerp(hd[1], -106 + bob, duro))
        sh = ((36 + G) * lado, -180 + bob)
        return _membro([sh, el, hd], camisa, 26, 18) + f'<circle cx="{hd[0]:.2f}" cy="{hd[1]:.2f}" r="10" fill="{PELE}" stroke="{AZ}" stroke-width="4"/>'
    corpo = braco(-1, IO(fa_))
    corpo += (f'<path d="M -36 {-118 + bob:.2f} L 36 {-118 + bob:.2f} L 38 {-86 + bob:.2f} L 4 {-86 + bob:.2f} L 0 {-96 + bob:.2f} L -4 {-86 + bob:.2f} L -38 {-86 + bob:.2f} Z" '
              f'fill="{SHORT_N}" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>')
    if gordo:
        corpo += (f'<path d="M -46 {-202 + bob:.2f} Q -80 {-150 + bob:.2f} -60 {-108 + bob:.2f} Q 4 {-90 + bob:.2f} 64 {-108 + bob:.2f} Q 86 {-154 + bob:.2f} 46 {-202 + bob:.2f} Q 0 {-216 + bob:.2f} -46 {-202 + bob:.2f} Z" fill="{camisa}" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>'
                  f'<path d="M -40 {-136 + bob:.2f} Q 6 {-118 + bob:.2f} 50 {-136 + bob:.2f}" stroke="#B5502A" stroke-width="3" fill="none" stroke-linecap="round" opacity=".55"/>')
    else:
        corpo += f'<rect x="-40" y="{-202 + bob:.2f}" width="80" height="90" rx="30" fill="{camisa}" stroke="{AZ}" stroke-width="4"/>'
        corpo += f'<rect x="-18" y="{-172 + bob:.2f}" width="36" height="26" rx="5" fill="#FFFDF8" stroke="{AZ}" stroke-width="3"/>'
        corpo += f'<path d="M -10 {-162 + bob:.2f} L 10 {-162 + bob:.2f} M -10 {-155 + bob:.2f} L 4 {-155 + bob:.2f}" stroke="{AZ}" stroke-width="2.6" stroke-linecap="round"/>'
    corpo += braco(1, IO(fb_))
    if ca.startswith('f:'):
        _, ol, bo, o = ca.split(':')
        cab = _cabeca('x', 0.0, gordo, v) + rosto(ol, bo, float(o))
    else:
        cab = _cabeca(ca, 0.0, gordo, v)
    corpo += f'<g transform="translate(0 {bob * 1.15:.2f}) rotate({2.5 * math.sin(2 * math.pi * 2 * pa):.2f} 0 -200)">{cab}</g>'
    body += f'<g transform="rotate({tronco:.2f} 0 {hy:.2f}) translate(0 {DY_CORPO + agacha:.2f})">{corpo}</g>'
    s += f'<g transform="rotate({lean:.2f} 0 0)">{body}</g>'
    return s


def cabeca_pos(tronco, agacha=0.0, lean=0.0, dx=0.0, dy=0.0):
    """onde fica um ponto da cabeça do boneco correndo (coordenadas locais). dx,dy relativos ao centro da cabeça."""
    hy = HIP_Y + agacha
    x, y = rot_pt(dx, -240 + DY_CORPO + agacha + dy, tronco, 0, hy)
    return rot_pt(x, y, lean, 0, 0)


# ------------------------------------------------------------------ balões (seta curta)
TL_ = 13


def balao_curto(x, y, w, h, tip, inner, sc, lado):
    if sc <= 0.001: return ''
    tx, ty = tip
    r = min(h / 2, 20)
    bx = cl(tx, x + 24, x + w - 24)
    p0, p1 = (bx - 10, y + h - 1.5), (bx + 10, y + h - 1.5)
    pt = (bx + cl(tx - bx, -6, 6), y + h + TL_)
    cover = f'<rect x="{bx - 8.5:.2f}" y="{y + h - 4:.2f}" width="17" height="4" fill="{BRANCO}"/>'
    ox, oy = pt
    tri = f'M {p0[0]:.2f} {p0[1]:.2f} L {pt[0]:.2f} {pt[1]:.2f} L {p1[0]:.2f} {p1[1]:.2f}'
    s_ = f'<path d="{tri} Z" fill="{NOITE}" transform="translate(4 5)"/>'
    s_ += f'<rect x="{x + 4:.2f}" y="{y + 5:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r:.2f}" fill="{NOITE}"/>'
    s_ += f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r:.2f}" fill="{BRANCO}" stroke="{NOITE}" stroke-width="3"/>'
    s_ += f'<path d="{tri}" fill="{BRANCO}" stroke="{NOITE}" stroke-width="3" stroke-linejoin="round"/>' + cover
    s_ += inner
    return grp(s_, 0, 0, sc, ox=ox, oy=oy)


def bal(v, estados, tail, cx, size=15):
    """balão de fala com textos que trocam; tail = ponto logo acima da cabeça. '*palavra*' sai em laranja."""
    out = ''
    for a, b, linhas in estados:
        pin = seg(v, a - 0.06, 0.28)
        pout = seg(v, b - 0.05, 0.14)
        if pin <= 0 or pout >= 1: continue
        lw = [tw(l.replace('*', ''), size, 800, -0.03) for l in linhas]
        w = max(lw) + 34
        lh = size * 1.24
        h = lh * len(linhas) + 20
        x = cl(cx - w / 2, 34, 326 - w)
        yt = tail[1] - TL_ - h
        inner = ''
        for i, l in enumerate(linhas):
            ws = []
            for wd in l.split(' '):
                ws.append((wd.replace('*', ''), LARANJA if wd.startswith('*') or wd.endswith('*') else AZUL))
            inner += words_line(x + w / 2, yt + 10 + size * 0.86 + i * lh, ws, size, 800, -0.03)
        out += f'<g opacity="{1 - pout:.3f}">{balao_curto(x, yt, w, h, tail, inner, B(pin) * lerp(1, 0.85, E(pout)), "baixo")}</g>'
    return out


def hi_words(s, kind):
    """'O segredo é *pouquinho.*' -> [(palavra, cor)] na cor do fundo."""
    c0, c1 = TXT[kind]
    return [(w.replace('*', ''), c1 if '*' in w else c0) for w in s.split(' ')]


def chao(x0, x1, y, kind, op=None):
    col = NOITE if kind == 'Y' else CREME
    o = (0.35 if kind == 'Y' else 0.5) if op is None else op
    return f'<path d="M {x0} {y} L {x1} {y}" stroke="{col}" stroke-width="2.6" stroke-linecap="round" opacity="{o:.3f}"/>'


def celular_mini(x, y, sc=1.0, glow=0.0):
    s = ''
    if glow > 0:
        s += f'<circle cx="0" cy="0" r="{14 + 10 * glow:.2f}" fill="{BRANCO}" opacity="{0.45 * glow:.3f}"/>'
    s += (f'<rect x="-8" y="-14" width="16" height="28" rx="3.5" fill="#10183A" stroke="{NOITE}" stroke-width="1.6"/>'
          f'<rect x="-6" y="-11" width="12" height="21" rx="2" fill="{LARANJA_V}"/>'
          f'<path d="M -2 -4 L 3 -0.5 L -2 3 Z" fill="{BRANCO}"/>')
    return em(x, y, sc, s)


def joelho(v, x, gy, w, feliz=True, q='joel'):
    o = fala(q, v)
    h = w * 1.37
    bob = -6 * o * abs(math.sin(v * 14))
    rot = 4 * o * math.sin(v * 17)
    a = art('joelho' if feliz else 'joelhoDor', x - w / 2, gy - h, w, h, v)
    return grp(a, 0, bob, 1 + 0.04 * o, rot=rot, ox=x, oy=gy)


def tracejado(x0, y0, x1, y1, col, p=1.0, sw=3.2, op=1.0):
    if p <= 0: return ''
    xe, ye = lerp(x0, x1, p), lerp(y0, y1, p)
    return (f'<path d="M {x0:.2f} {y0:.2f} L {xe:.2f} {ye:.2f}" stroke="{col}" stroke-width="{sw}" stroke-dasharray="7 6" '
            f'stroke-linecap="round" fill="none" opacity="{op:.3f}"/>')


# ------------------------------------------------------------------ cena 1: o Sonhador viu o vídeo que viralizou
GY1, SC1, X1 = 494, 0.62, 160


def cena1(t, v):
    s = chao(60, 300, GY1 + 2, 'Y')
    o = fala('sonh', v)
    glow = 0.6 + 0.4 * math.sin(v * 6)
    hand = f'<g transform="translate(66 -150) rotate(-12) scale(1.9)">{celular_mini(0, 0, 1, glow)}</g>'
    cu = 0.45 * IO(seg(v, M['inclinar'] + 0.2, 0.6))       # já começa a se inclinar, todo animado
    s += em(X1, GY1, SC1, sonh(v, cara('arc', 'smile', o), mao=1.0, curva=cu, extra=hand))
    pv = seg(v, M['viral'] - 0.08, 0.4)
    if pv > 0:
        s += tag(270, 362, 'viralizou', pv, LARANJA_V, 14, BRANCO, 1 + 0.04 * math.sin(v * 6) * seg(v, M['viral'] + 0.4, 0.3))
    s += bal(v, [(M['vi'] - 0.08, M['pra_correr'] - 0.1, ['Vi num vídeo que', '*viralizou:*']),
                 (M['pra_correr'] - 0.1, CENAS[0][2] - 0.1, ['pra correr fácil, é só', '*inclinar o corpo!*'])],
             (X1 + 6, GY1 - 294 * SC1 - 2), X1 + 20)
    return s


# ------------------------------------------------------------------ cena 2: cheirando o asfalto, depois poste de luz
GY2 = 484
XC2, SCC2 = 92, 0.5
XS2, SCS2 = 186, 0.52
PARA2 = M['corr1_fim'] + 0.15         # todo mundo para; o Sonhador trava reto feito poste


def _pr2(v):
    a = seg(v, CENAS[1][1] - 0.4, 0.1) * (1 - seg(v, PARA2 - 0.05, 0.12))
    return dict(k=a, T=0.46, Lland=24, Lpush=34, lift=26, heel=6, vel=200)


def _ps2(v):
    a = seg(v, CENAS[1][1] - 0.4, 0.1) * (1 - seg(v, PARA2 - 0.05, 0.12))
    return dict(k=a, T=0.42, Lland=20, Lpush=26, lift=16, heel=4, vel=200)


PC2 = Passada(CENAS[1][1] - 1, CENAS[1][2] + 1, _pr2)
PS2 = Passada(CENAS[1][1] - 1, CENAS[1][2] + 1, _ps2)
T2, AG2 = 74.0, 18.0                   # tronco quase deitado e quadril baixo


def cheiro(x, y, v, op=1.0):
    """tracinhos de quem está fungando o chão."""
    s = ''
    for i in range(3):
        ph = ((v * 1.6 + i / 3) % 1)
        xx = x + 4 + 26 * ph
        yy = y + 2 + 5 * i
        o = op * math.sin(math.pi * ph)
        s += (f'<path d="M {xx:.2f} {yy:.2f} q 4 -4 8 0 t 8 0" stroke="{CREME}" stroke-width="2.6" fill="none" '
              f'stroke-linecap="round" opacity="{o:.3f}"/>')
    return s


def poste(x, gy, h, p, v):
    if p <= 0: return ''
    top = gy - h
    s = f'<ellipse cx="{x + 4}" cy="{gy + 2}" rx="22" ry="5" fill="{AZ}" opacity="0.18"/>'
    luz = 0.5 + 0.12 * math.sin(v * 9)
    s += (f'<path d="M {x + 27} {top - 6} L {x + 41} {top - 6} L {x + 68} {gy - 4} L {x} {gy - 4} Z" fill="{AMARELO_C}" opacity="{0.26 * luz:.3f}"/>')
    d = f'M {x} {gy} L {x} {top + 18} Q {x} {top - 14} {x + 26} {top - 14} L {x + 34} {top - 14}'
    s += f'<path d="{d}" stroke="{NOITE}" stroke-width="12" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    s += f'<path d="{d}" stroke="{CREME}" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    s += f'<rect x="{x + 22}" y="{top - 16}" width="26" height="12" rx="5" fill="{AMARELO_C}" stroke="{NOITE}" stroke-width="2.6"/>'
    s += f'<rect x="{x - 10}" y="{gy - 16}" width="20" height="16" rx="3" fill="{CREME}" stroke="{NOITE}" stroke-width="2.6"/>'
    return grp(s, 0, 0, B(p), ox=x, oy=gy)


def cena2(t, v):
    s = ''
    andando = v < PARA2
    desloc = PC2.dist(v) * 0.5
    s += chao_corre(30, 330, GY2 + 2, desloc, 1.0 if andando else 0.0, CREME) if andando else chao(30, 330, GY2 + 2, 'Z')
    oc = fala('corr', v)
    ri = abs(math.sin(v * 11)) if v < M['o_ta'] - 0.1 else 0.0          # gargalhada antes de falar
    if andando:
        s += em(XC2, GY2, SCC2, corre(PC2, v, cara('arc', 'smile', max(oc, 0.7 * ri)), False, 6))
        s += em(XS2, GY2, SCS2, corre(PS2, v, 'feliz', True, T2, AG2))
        nx, ny = cabeca_pos(T2, AG2, 0, 26, 70)
        s += cheiro(XS2 + nx * SCS2, GY2 + ny * SCS2, v, seg(v, M['cheirando'] - 0.6, 0.4))
    else:
        pp = seg(v, PARA2, 0.18)
        s += em(XC2, GY2, SCC2, corr(v, cara('arc', 'smile', max(oc, 0.6 * abs(math.sin(v * 10)) * (v < M['agora'] - 0.1)))))
        trava = grp(sonh(v, cara('wide', 'flat', 0), curva=-0.22), 0, -6 * (1 - E(pp)), ox=0, oy=0)
        s += em(XS2, GY2, SCS2, trava)
        s += poste(258, GY2, 182, seg(v, M['poste'] - 0.15, 0.4), v)
    s += bal(v, [(M['o_ta'] - 0.1, PARA2, ['Ô, tá correndo ou tá', '*cheirando o asfalto?*']),
                 (M['agora'] - 0.08, CENAS[1][2] - 0.1, ['Agora virou', '*poste de luz.*'])],
             (XC2 + 4, GY2 - 294 * SCC2 - 2), XC2 + 40)
    return s


# ------------------------------------------------------------------ cena 3: o Joelho, de folga
GY3, JW3 = 476, 150


def cena3(t, v):
    s = chao(60, 300, GY3 + 2, 'Y')
    s += joelho(v, 180, GY3, JW3, True)
    s += P.ar(214, GY3 - JW3 * 1.37 + 40, seg(v, M['suspiro'] + 0.05, 0.9), 1.1)
    s += bal(v, [(M['dessa'] - 0.08, M['alivio'] - 0.08, ['Dessa vez eu nem', 'tô na *história.*']),
                 (M['alivio'] - 0.08, CENAS[2][2] - 0.1, ['*Que alívio.*'])], (186, GY3 - JW3 * 1.37 + 18), 186)
    s += tag(180, 528, 'Joelho de folga', seg(v, M['alivio'] + 0.1, 0.4), BRANCO, 14, AZUL)
    return s


# ------------------------------------------------------------------ cena 4: do tornozelo, não da cintura
CY4, CH4, CW4 = 250, 224, 136
CX4 = (36, 188)
GY4 = CY4 + CH4 - 22
SC4 = 0.43


def quadro_demo(x, titulo, ok, p, pb, inner):
    if p <= 0: return ''
    s = rrect(x, CY4, CW4, CH4, 20, BRANCO, NOITE, 3, (6, 7))
    s += text(x + CW4 / 2, CY4 + 30, titulo, 17, 800, AZUL, 'middle', -0.03)
    s += f'<path d="M {x + 14} {GY4 + 2} L {x + CW4 - 14} {GY4 + 2}" stroke="{AZUL}" stroke-width="2" opacity=".3"/>'
    s += inner
    s += badge(x + CW4 - 6, CY4 + 6, ok, 15) if pb > 0 and False else ''
    out = grp(s, 0, 0, B(p), ox=x + CW4 / 2, oy=CY4 + CH4)
    if pb > 0:
        out += grp(badge(0, 0, ok, 15), x + CW4 - 8, CY4 + 6, B(pb))
    return out


def cena4(t, v):
    s = ''
    oc = fala('corr', v)
    s += title(180, 188, [hi_words('O segredo é *pouquinho.*', 'Z')], 23, v, M['segredo'] - 0.05, 0.1)
    # tornozelo: o corpo inteiro inclina, reto como tábua
    p1 = seg(v, M['tornozelo'] - 0.12, 0.45)
    a1 = 9 * IO(seg(v, M['tornozelo'] + 0.35, 0.7))
    x1 = CX4[0] + CW4 / 2 - 6
    fig = corr(v, cara('dot', 'smile', 0.0))
    pl = seg(v, M['inteiro'] - 0.05, 0.5)
    linha = tracejado(0, -4, 0, -300, VERDE, E(pl), 4.5 / 1, 1.0) if pl > 0 else ''
    g1 = em(x1, GY4, SC4, f'<g transform="rotate({a1:.2f} 0 -4)">{fig}{linha}</g>')
    s += quadro_demo(CX4[0], 'Tornozelo', True, p1, seg(v, M['tornozelo'] + 0.6, 0.35), g1)
    # cintura: dobra no quadril
    p2 = seg(v, M['cintura'] - 0.12, 0.45)
    c2 = 2.1 * IO(seg(v, M['cintura'] + 0.25, 0.6))
    x2 = CX4[1] + CW4 / 2 - 22
    fig2 = corr(v, cara('dot', 'frown', 0.0), curva=c2)
    pl2 = seg(v, M['inteiro'] + 0.25, 0.5)
    if pl2 > 0:
        hx, hy = rot_pt(0, -300, 26 * c2, 0, -110)
        fig2 += (tracejado(0, -4, 0, -110, VERMELHO, E(pl2), 4.5) +
                 tracejado(0, -110, hx, hy, VERMELHO, E(seg(v, M['inteiro'] + 0.5, 0.5)), 4.5))
    shake = 2.2 * math.sin(v * 40) * seg(v, M['demais'], 0.1) * (1 - seg(v, M['demais'] + 0.5, 0.2))
    g2 = em(x2 + shake, GY4, SC4, fig2)
    s += quadro_demo(CX4[1], 'Cintura', False, p2, seg(v, M['cintura'] + 0.5, 0.35), g2)
    # pílulas embaixo
    pt = seg(v, M['tabua'] - 0.08, 0.4) * (1 - seg(v, M['demais'] - 0.12, 0.14))
    if pt > 0:
        s += grp(pill(0, 0, 'Reto como uma tábua', 15, BRANCO, AZUL, 800, 2.6, (3, 4))[0], 180, 522, B(pt))
    pd = seg(v, M['demais'] - 0.05, 0.4)
    if pd > 0:
        s += grp(pill(0, 0, 'Inclinar demais pesa', 15, AMARELO_C, NOITE, 800, 2.6, (3, 4))[0], 180, 522, B(pd))
    return s


# ------------------------------------------------------------------ cena 5: o teste da queda e o olhar lá na frente
GY5, SC5, X5 = 468, 0.58, 128
CAI0, CAI1 = M['caindo'] + 0.1, M['caindo_fim'] + 0.35
PASSO = M['sai'] - 0.05             # o pé sai sozinho: começa a correr
A_CAI = 13.0
T5, L5 = 9.0, 3.0


def _ps5(v):
    a = seg(v, PASSO, 0.25)
    return dict(k=a, T=0.44, Lland=26, Lpush=38, lift=30, heel=6, vel=230)


PS5 = Passada(PASSO - 1, CENAS[4][2] + 1, _ps5)


def bandeira(x, gy, p, label):
    if p <= 0: return ''
    s = f'<path d="M {x} {gy} L {x} {gy - 70}" stroke="{NOITE}" stroke-width="4" stroke-linecap="round"/>'
    s += f'<path d="M {x} {gy - 70} L {x + 26} {gy - 61} L {x} {gy - 52} Z" fill="{VERMELHO}" stroke="{NOITE}" stroke-width="2.6" stroke-linejoin="round"/>'
    s += grp(pill(0, 0, label, 12, BRANCO, AZUL, 800, 2.4, (3, 4))[0], x, gy + 22)
    return grp(s, 0, 0, B(p), ox=x, oy=gy)


def cena5(t, v):
    s = ''
    s += title(180, 188, [hi_words('Faz o *teste.*', 'Y')], 26, v, M['teste'] - 0.05, 0.12)
    corre_ = v >= PASSO
    if corre_:
        s += chao_corre(30, 330, GY5 + 2, PS5.dist(v) * SC5, 1.0, NOITE)
    else:
        s += chao(30, 330, GY5 + 2, 'Y')
    ps = seg(v, M['em_pe'] - 0.12, 0.4)
    if not corre_:
        a = A_CAI * IO(seg(v, CAI0, CAI1 - CAI0))
        wob = 0.6 * math.sin(v * 7) * seg(v, CAI1, 0.2)
        fig = sonh(v, cara('dot', 'o' if a > 6 else 'smile', 0.0))
        pl = seg(v, CAI0 - 0.1, 0.4)
        lin = tracejado(-74, -10, -74, -300, NOITE, E(pl), 4.5, 0.75) if pl > 0 else ''
        s += grp(em(X5, GY5, SC5, f'<g transform="rotate({a + wob:.2f} 0 -4)">{lin}{fig}</g>'), 0, 0, B(ps), ox=X5, oy=GY5)
        # arco do ângulo no pé
        if a > 0.5:
            r = 50
            ang = math.radians(a)
            ex, ey = X5 + r * math.sin(ang), GY5 - 2 - r * math.cos(ang)
            s += f'<path d="M {X5} {GY5 - 2 - r} A {r} {r} 0 0 1 {ex:.2f} {ey:.2f}" stroke="{NOITE}" stroke-width="3" fill="none" opacity=".7"/>'
            s += tracejado(X5, GY5 - 2, X5, GY5 - 2 - r - 10, NOITE, 1.0, 2.4, 0.45)
    else:
        o = 0.0
        s += em(X5, GY5, SC5, corre(PS5, v, cara('arc', 'smile', 0.0), True, T5, 0, 0, L5))
        # olhar lá na frente (e não pro pé)
        ex_, ey_ = cabeca_pos(T5, 0, L5, 20, -2)
        ex, ey = X5 + ex_ * SC5, GY5 + ey_ * SC5
        po = seg(v, M['olha'] - 0.05, 0.5)
        s += tracejado(ex + 8, ey, 286, ey + 20, ROYAL, E(po), 3.4)
        s += bandeira(292, GY5, seg(v, M['olha'] + 0.35, 0.4), 'uns 20 m')
        s += check(300, ey + 4, seg(v, M['olha'] + 0.5, 0.3), True) if False else ''
        pn = seg(v, M['nao_pe'] - 0.05, 0.4) * (1 - seg(v, CENAS[4][2] - 0.35, 0.2))
        if pn > 0:
            fx, fy = X5 + 34 * SC5 * 1.6, GY5 - 6
            s += tracejado(ex + 4, ey + 8, fx, fy, VERMELHO, E(pn), 3.2, 0.9)
            s += grp(badge(0, 0, False, 12), (ex + fx) / 2 + 16, (ey + fy) / 2, B(seg(v, M['nao_pe'] + 0.25, 0.3)))
    s += tag(180, 530, 'Essa é a inclinação', seg(v, M['essa'] - 0.08, 0.4) * (1 - seg(v, M['olha'] - 0.2, 0.15)), BRANCO, 15, AZUL)
    pq = seg(v, M['quando'] - 0.08, 0.4) * (1 - seg(v, M['essa'] - 0.2, 0.15))
    s += tag(180, 530, 'O pé sai sozinho', pq, BRANCO, 15, AZUL)
    pc = seg(v, CAI0 - 0.1, 0.4) * (1 - seg(v, M['quando'] - 0.2, 0.15))
    s += tag(180, 530, 'Caindo devagar', pc, BRANCO, 15, AZUL)
    pe = seg(v, M['em_pe'] - 0.1, 0.4) * (1 - seg(v, CAI0 - 0.2, 0.15))
    s += tag(180, 530, 'Em pé, corpo reto', pe, BRANCO, 15, AZUL)
    return s


def check(x, y, p, ok=True):
    if p <= 0: return ''
    return grp(badge(0, 0, ok, 12), x, y, B(p))


# ------------------------------------------------------------------ cena 6: ficou leve! pouquinho, não mergulho
GY6 = 430
XS6, SCS6 = 232, 0.54
XC6, SCC6 = 96, 0.5


def _p6(v):
    return dict(k=1.0, T=0.44, Lland=26, Lpush=38, lift=30, heel=6, vel=230)


PS6 = Passada(CENAS[5][1] - 1.5, CENAS[5][2] + 1, _p6)
PC6 = Passada(CENAS[5][1] - 1.3, CENAS[5][2] + 1, _p6)
GX, GYG, GR = 180, 528, 44


def gauge(v, p):
    if p <= 0: return ''
    s = ''
    def arc(a0, a1, col):
        x0, y0 = GX + GR * math.cos(math.radians(a0)), GYG - GR * math.sin(math.radians(a0))
        x1, y1 = GX + GR * math.cos(math.radians(a1)), GYG - GR * math.sin(math.radians(a1))
        return f'<path d="M {x0:.2f} {y0:.2f} A {GR} {GR} 0 0 1 {x1:.2f} {y1:.2f}" stroke="{col}" stroke-width="12" fill="none"/>'
    s += f'<path d="M {GX - GR - 9} {GYG} A {GR + 9} {GR + 9} 0 0 1 {GX + GR + 9} {GYG}" stroke="{NOITE}" stroke-width="7" fill="none" stroke-linecap="round"/>'
    s += f'<path d="M {GX - GR + 9} {GYG} A {GR - 9} {GR - 9} 0 0 1 {GX + GR - 9} {GYG}" stroke="{NOITE}" stroke-width="5" fill="none" stroke-linecap="round"/>'
    s += arc(180, 122, VERDE) + arc(122, 64, AMARELO_C) + arc(64, 0, VERMELHO)
    # agulha: verde no pouquinho, vai pro vermelho no mergulho e volta
    a = 152
    pm = IO(seg(v, M['mergulho'] - 0.15, 0.35)) * (1 - IO(seg(v, M['corr5_fim'] + 0.15, 0.4)))
    a = lerp(152, 22, pm) + 3 * math.sin(v * 30) * pm
    nx, ny = GX + (GR - 4) * math.cos(math.radians(a)), GYG - (GR - 4) * math.sin(math.radians(a))
    s += f'<path d="M {GX} {GYG} L {nx:.2f} {ny:.2f}" stroke="{NOITE}" stroke-width="7" stroke-linecap="round"/>'
    s += f'<path d="M {GX} {GYG} L {nx:.2f} {ny:.2f}" stroke="{BRANCO}" stroke-width="3" stroke-linecap="round"/>'
    s += f'<circle cx="{GX}" cy="{GYG}" r="7" fill="{BRANCO}" stroke="{NOITE}" stroke-width="3"/>'
    s += text(GX - GR - 12, GYG + 22, 'pouquinho', 13, 800, CREME, 'middle', -0.02)
    s += text(GX + GR + 12, GYG + 22, 'mergulho', 13, 800, CREME, 'middle', -0.02, op=0.55 + 0.45 * pm)
    return grp(s, 0, 0, B(p), ox=GX, oy=GYG)


def cena6(t, v):
    s = chao_corre(30, 330, GY6 + 2, PS6.dist(v) * SCS6, 1.0, CREME)
    os_ = fala('sonh', v)
    oc = fala('corr', v)
    s += em(XC6, GY6, SCC6, corre(PC6, v, cara('dot', 'smile', oc), False, 8, 0, 0, 2.5))
    s += em(XS6, GY6, SCS6, corre(PS6, v, cara('wide' if v < M['leve'] - 0.05 else 'arc', 'smile', os_), True, T5, 0, 0, L5))
    hx, hy = cabeca_pos(T5, 0, L5, 0, -56)
    s += bal(v, [(M['ue'] - 0.08, M['leve'] - 0.08, ['Ué…']), (M['leve'] - 0.08, M['pouquinho2'] - 0.12, ['Ué… *ficou leve!*'])],
             (XS6 + hx * SCS6, GY6 + hy * SCS6 - 2), XS6 - 10)
    cx_, cy_ = cabeca_pos(8, 0, 2.5, 0, -56)
    s += bal(v, [(M['pouquinho2'] - 0.08, M['mais'] - 0.08, ['*Pouquinho.*']),
                 (M['mais'] - 0.08, CENAS[5][2] - 0.1, ['Mais que isso', 'é *mergulho.*'])],
             (XC6 + cx_ * SCC6, GY6 + cy_ * SCC6 - 2), XC6 + 40)
    s += gauge(v, seg(v, M['pouquinho2'] - 0.1, 0.4))
    return s


# ------------------------------------------------------------------ fecho: logo, a técnica no app e o botão
TEC_VB = '40 4 220 326'


def tec_thumb(x, y, v):
    sz = 62
    vb, inner = smil.inner(ART['tec_postura'], v)
    s = f'<clipPath id="thc"><rect x="{x}" y="{y}" width="{sz}" height="{sz}" rx="16"/></clipPath>'
    s += f'<rect x="{x}" y="{y}" width="{sz}" height="{sz}" rx="16" fill="#FFF1C2"/>'
    s += (f'<g clip-path="url(#thc)"><svg x="{x}" y="{y}" width="{sz}" height="{sz}" viewBox="{TEC_VB}" '
          f'preserveAspectRatio="xMidYMid meet">{inner}</svg></g>')
    s += f'<rect x="{x}" y="{y}" width="{sz}" height="{sz}" rx="16" fill="none" stroke="{AZUL}" stroke-width="3"/>'
    return s


def card_app(v, p):
    if p <= 0: return ''
    x, y, w, h = 36, 0, 288, 94
    s = f'<rect x="{x + 4}" y="{y + 4}" width="{w}" height="{h}" rx="20" fill="{AZUL}"/>'
    s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" fill="{BRANCO}" stroke="{AZUL}" stroke-width="3"/>'
    s += tec_thumb(x + 16, y + 16, v)
    s += text(x + 92, y + 42, 'Corpo alto', 15, 800, AZUL, 'start', -0.02)
    s += text(x + 92, y + 62, 'Tronco reto, olhar à frente', 13, 600, '#34479A', 'start', -0.01)
    return s


BTN_FILL, BTN_TXT = AZUL, BRANCO


def botao():
    fs = 14
    lw = tw('Começar hoje', fs, 800, -0.02)
    aw = 12
    bw_ = lw + 7 + aw + 36
    bt = rrect(-bw_ / 2, -17, bw_, 34, 17, BTN_FILL, NOITE, 2.4, (3, 4))
    x0 = -bw_ / 2 + 18
    bt += text(x0, 5, 'Começar hoje', fs, 800, BTN_TXT, 'start', -0.02)
    ax_ = x0 + lw + 7
    bt += (f'<path d="M {ax_:.2f} 0 L {ax_ + aw:.2f} 0 M {ax_ + aw - 4.5:.2f} -4.5 L {ax_ + aw:.2f} 0 L {ax_ + aw - 4.5:.2f} 4.5" '
           f'fill="none" stroke="{BTN_TXT}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>')
    return bt


DYF = 8
LOGO_T = 108 + DYF


def fecho(t, v):
    s = logo(180, LOGO_T, 30, ROYAL, NOITE, t=v, t0=FECHO + 0.05)
    t0 = M['essa_e'] - 0.05
    s += text(180, 242 + DYF, 'Técnica em 1 minuto', 12, 700, ROYAL, 'middle', 0.02, op=E(seg(v, t0, 0.4)))
    s += title(180, 252 + DYF, [hi_words('Correr leve também', 'Y'), hi_words('se *aprende*', 'Y')], 22, v, t0 + 0.15, 0.08)
    pc = seg(v, M['essa_e'] + 1.0, 0.5)
    s += grp(card_app(v, pc), 0, 326 + DYF + 16 * (1 - E(pc)), op=cl(pc * 2.5))
    s += tag(180, 456 + DYF, 'Plano do zero aos 5 km', seg(v, M['junto'] - 0.05, 0.4), BRANCO, 14, AZUL)
    tb = M['comeca'] - 0.1
    pb = seg(v, tb, 0.5)
    pulse = 1 + 0.035 * max(0, math.sin((v - tb - 0.6) * 4.2)) if v > tb + 0.6 else 1
    s += grp(botao(), 180, 506 + DYF, B(pb) * pulse)
    return s


FUN = {'s1': cena1, 's2': cena2, 's3': cena3, 's4': cena4, 's5': cena5, 's6': cena6, 'fecho': fecho}


def mini(op=1.0, dy=0.0, kind='Z'):
    if op <= 0: return ''
    cb, ca = (ROYAL, NOITE) if kind == 'Y' else (AMARELO_C, CREME)
    return f'<g opacity="{op:.3f}">{logo(180, 96 + dy, 23, cb, ca, sw=2)}</g>'


def mini_state(v):
    pin = seg(v, -0.2, 0.45)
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
    out.append(mini(mop, mdy, prev))
    if prev != kind:
        p = E(seg(v, CENAS[cur][1] - 0.15, 0.6))
        out.append(f'<clipPath id="wp"><circle cx="{WIPE_C[0]}" cy="{WIPE_C[1]}" r="{430 * p:.2f}"/></clipPath>')
        out.append(f'<g clip-path="url(#wp)">{bg(kind)}{mini(mop, mdy, kind)}</g>')
    for nome, a, b, _ in CENAS:
        if v < a - 0.3 or v > b + 0.35: continue
        if nome == 'fecho':
            out.append(FUN[nome](t, v))
        elif nome == 's1':
            out.append(grp(FUN[nome](t, v), whip(v, -5, b), 0))
        else:
            dx = whip(v, a, b)
            if abs(dx) > 400: continue
            out.append(grp(FUN[nome](t, v), dx, 0))
    out.append('</svg>')
    return ''.join(out)
