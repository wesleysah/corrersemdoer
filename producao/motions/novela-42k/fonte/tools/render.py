"""Motion 'Cada um tem o seu 42K' (refeito): os personagens falam, laranja e azul intercalados.
Cada quadro é função pura do tempo t. v = tempo do vídeo sem o OFF (linha do tempo das falas em tl.py)."""
import sys, math, json, random
sys.path.insert(0, '/home/user/n42/tools')
from lib import *
import base as Bs
Bs.ETIQUETA = True
from base import (card, tag, painel, palco, whip, linha_txt, balao_fala, Passada, corredor, festa_cheinho,
                  _membro, _tenis, _cabeca, AZ, AMA, SHORT, MARA_PELE, MARA_PELE2, MARA_CAB, CX, CY, CW, CH, PX, PY, PW, PH, WIPE_C)
import pecas as P
import canela as C

OFF = 0.25
_TL = json.load(open('/home/user/n42/aud/tl.json'))
M, ENV = _TL['M'], _TL['env']
DUR = OFF + M['fim'] + 1.7
CENAS = [('s1', -1.0, 7.85, 'A'), ('s2', 7.85, 12.55, 'L'), ('s3', 12.55, 20.35, 'A'), ('s4', 20.35, 29.15, 'L'),
         ('s5', 29.15, 40.45, 'A'), ('s6', 40.45, 46.30, 'L'), ('s7', 46.30, 52.30, 'A'), ('s8', 52.30, 58.20, 'L'),
         ('fecho', 58.20, 999, 'A')]
FECHO = 58.20
BTN, BTN_TXT = AMARELO_C, NOITE


def k(t):
    return t - OFF


def fala(q, v):
    """abertura da boca (0..1) pelo volume da fala do personagem."""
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
    elif olhos == 'triste':
        s += (f'<circle cx="-15" cy="-236" r="5" fill="{AZ}"/><circle cx="15" cy="-236" r="5" fill="{AZ}"/>'
              f'<path d="M -26 -248 L -8 -255" stroke="{AZ}" stroke-width="4" stroke-linecap="round"/>'
              f'<path d="M 26 -248 L 8 -255" stroke="{AZ}" stroke-width="4" stroke-linecap="round"/>')
    else:  # dot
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


# ------------------------------------------------------------------ peças
def em(x, gy, sc, inner):
    return f'<g transform="translate({x:.2f} {gy:.2f}) scale({sc:.4f})">{inner}</g>'


def sonh(v, ca, mao=0.0, curva=0.0, outra='solta', ofego=0.0, extra=''):
    return P.parado(v, ca, True, curva, mao, ofego=ofego, outra=outra, extra=extra)


def corr(v, ca, extra=''):
    return P.parado(v, ca, False, 0.0, 0.0, outra='solta', extra=extra)


MED_COR = ['#EE3B2E', '#2F6BEA', '#FF6B2C', '#22B35E', '#FFE14A', '#8CCBEF', '#E85A9B']


def _med_pos():
    rnd = random.Random(42)
    pos = []
    for y, n in ((-190, 5), (-174, 6), (-158, 6), (-142, 5), (-126, 5)):
        for i in range(n):
            x = (i - (n - 1) / 2) * 15 + rnd.uniform(-2.5, 2.5)
            pos.append((x, y + rnd.uniform(-3, 3), MED_COR[rnd.randrange(len(MED_COR))]))
    return pos


MED_POS = _med_pos()


def medalha(x, y, r, rib, nx, ny, sw=0.0):
    return (f'<path d="M {nx - 5:.2f} {ny:.2f} L {x + sw:.2f} {y - r * 0.6:.2f} L {nx + 5:.2f} {ny:.2f}" fill="none" stroke="{rib}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<circle cx="{x + sw:.2f}" cy="{y:.2f}" r="{r}" fill="#F6C431" stroke="{AZ}" stroke-width="3"/>'
            f'<circle cx="{x + sw:.2f}" cy="{y:.2f}" r="{r * 0.42:.2f}" fill="none" stroke="#D99A12" stroke-width="2"/>')


def mara(v, ca, palmas=0.0, nmed=30, med_t0=None):
    """Maratonista de frente, parada. palmas: 0 braços soltos, 1 batendo palmas. nmed: medalhas penduradas."""
    hy = -110
    s = f'<ellipse cx="0" cy="2" rx="52" ry="8" fill="{AZ}" opacity="0.14"/>'
    for i, (hx, ax_) in enumerate(((-12, -16), (12, 16))):
        s += _membro([(hx, hy), (hx * 1.1, -58), (ax_, -9)], MARA_PELE2 if i == 0 else MARA_PELE)
        s += _tenis(ax_ + (6 if i else -6), -8, 0)
    resp = math.sin(v * 2 * math.pi * 0.5)
    c = f'<path d="M -36 -118 L 36 -118 L 38 -86 L 4 -86 L 0 -96 L -4 -86 L -38 -86 Z" fill="{SHORT}" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>'
    c += f'<rect x="-32" y="-178" width="64" height="68" rx="18" fill="{MARA_PELE}" stroke="{AZ}" stroke-width="4"/>'
    c += f'<rect x="-40" y="-206" width="80" height="42" rx="18" fill="#22B35E" stroke="{AZ}" stroke-width="4"/>'
    # braços
    for lado in (-1, 1):
        sh = (36 * lado, -190)
        if palmas > 0:
            bate = abs(math.sin(v * 2 * math.pi * 2.2))
            hx = lado * lerp(10, 4 + 16 * bate, palmas)
            hd = (lerp(42 * lado, hx, palmas), lerp(-104, -176, palmas))
            el = (lerp(46 * lado, 58 * lado, palmas), lerp(-142, -140, palmas))
        else:
            hd, el = (42 * lado, -104), (47 * lado, -142)
        c += _membro([sh, el, hd], MARA_PELE, 24, 16) + f'<circle cx="{hd[0]:.2f}" cy="{hd[1]:.2f}" r="10" fill="{MARA_PELE}" stroke="{AZ}" stroke-width="4"/>'
    # medalhas: as 3 oficiais + as que vão aparecendo
    sw = 1.5 * resp
    meds = ''
    for j, (x, y, rib) in enumerate(MED_POS[:max(0, nmed - 3)]):
        p = 1.0 if med_t0 is None else B(seg(v, med_t0 + j * 0.045, 0.22))
        if p <= 0: continue
        nx = x * 0.22
        m = medalha(x, y, 8.5, rib, nx, -206, sw)
        meds += grp(m, 0, 0, p, ox=x, oy=y)
    for cx_, cy_, rib in ((-22, -168, '#EE3B2E'), (22, -168, '#2F6BEA'), (0, -160, '#FF6B2C')):
        meds += medalha(cx_, cy_, 11, rib, cx_ * 0.4, -206, sw)
    c += meds
    c += f'<g transform="translate(0 {-1.2 * resp:.2f})">{_cabeca("x", 0.0, False, v, True)}{rosto(*ca.split(":")[1:3], float(ca.split(":")[3]))}</g>'
    s += c
    return s


TL = 13   # comprimento da seta do balão


def balao_curto(x, y, w, h, tip, inner, sc, lado):
    """balão com seta curta e triangular. lado 'baixo': seta sai de baixo; 'esq': sai da lateral esquerda."""
    if sc <= 0.001: return ''
    tx, ty = tip
    r = min(h / 2, 20)
    if lado == 'esq':
        by = cl(ty, y + r * 0.6 + 8, y + h - r * 0.6 - 8)
        p0, p1 = (x + 1.5, by - 9), (x + 1.5, by + 9)
        pt = (x - TL, by + cl(ty - by, -6, 6))
        cover = f'<rect x="{x - 1:.2f}" y="{by - 7.5:.2f}" width="4" height="15" fill="{BRANCO}"/>'
        ox, oy = pt
    else:
        bx = cl(tx, x + 24, x + w - 24)
        p0, p1 = (bx - 10, y + h - 1.5), (bx + 10, y + h - 1.5)
        pt = (bx + cl(tx - bx, -6, 6), y + h + TL)
        cover = f'<rect x="{bx - 8.5:.2f}" y="{y + h - 4:.2f}" width="17" height="4" fill="{BRANCO}"/>'
        ox, oy = pt
    tri = f'M {p0[0]:.2f} {p0[1]:.2f} L {pt[0]:.2f} {pt[1]:.2f} L {p1[0]:.2f} {p1[1]:.2f}'
    s_ = f'<path d="{tri} Z" fill="{NOITE}" transform="translate(4 5)"/>'
    s_ += f'<rect x="{x + 4:.2f}" y="{y + 5:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r:.2f}" fill="{NOITE}"/>'
    s_ += f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r:.2f}" fill="{BRANCO}" stroke="{NOITE}" stroke-width="3"/>'
    s_ += f'<path d="{tri}" fill="{BRANCO}" stroke="{NOITE}" stroke-width="3" stroke-linejoin="round"/>' + cover
    s_ += inner
    return grp(s_, 0, 0, sc, ox=ox, oy=oy)


def bal(v, estados, tail, cx, ytop=None, size=15, fade_to=None, lado='baixo'):
    """balão de fala com textos que trocam, colado no personagem: tail = ponto da cabeça (ou da boca, com lado='esq').
    estados = [(a, b, [linhas])]; '*palavra*' sai em laranja. O balão cresce para cima a partir da cabeça."""
    out = ''
    for a, b, linhas in estados:
        pin = seg(v, a - 0.06, 0.28)
        pout = seg(v, b - 0.05, 0.14)
        if pin <= 0 or pout >= 1: continue
        lw = [tw(l.replace('*', ''), size, 800, -0.03) for l in linhas]
        w = max(lw) + 34
        lh = size * 1.24
        h = lh * len(linhas) + 20
        if lado == 'esq':
            x = tail[0] + TL
            yt = tail[1] - h / 2 - 4
        else:
            x = cl(cx - w / 2, 34, 326 - w)
            yt = tail[1] - TL - h
        inner = ''
        for i, l in enumerate(linhas):
            ws = []
            for wd in l.split(' '):
                hi = wd.startswith('*')
                ws.append((wd.replace('*', ''), LARANJA if hi else AZUL))
            inner += words_line(x + w / 2, yt + 10 + size * 0.86 + i * lh, ws, size, 800, -0.03)
        op = 1 - pout
        if fade_to is not None: op *= lerp(1, fade_to[1], E(seg(v, fade_to[0], 0.3)))
        out += f'<g opacity="{op:.3f}">{balao_curto(x, yt, w, h, tail, inner, B(pin) * lerp(1, 0.85, E(pout)), lado)}</g>'
    return out


def caixa_tenis(x, y, w=48, h=13, col=LARANJA_V):
    return (f'<rect x="{x - w / 2:.2f}" y="{y - h:.2f}" width="{w}" height="{h}" rx="2.5" fill="{col}" stroke="{NOITE}" stroke-width="2.2"/>'
            f'<path d="M {x - w / 2:.2f} {y - h + 4:.2f} L {x + w / 2:.2f} {y - h + 4:.2f}" stroke="{NOITE}" stroke-width="1.6"/>'
            f'<path d="M {x - 8:.2f} {y - 3.5:.2f} Q {x:.2f} {y - 1:.2f} {x + 10:.2f} {y - 6.5:.2f}" stroke="{BRANCO}" stroke-width="2" fill="none" stroke-linecap="round"/>')


CX_COR = [LARANJA_V, '#2F6BEA', VERDE, VERMELHO, AMARELO_C, '#E85A9B', '#8CCBEF', LARANJA_V, '#2F6BEA', VERDE]


def torre(x, gy, v, t0, n=10, w=48, h=13, dur=0.07, tremor=0.0):
    s = ''
    for i in range(n):
        p = 1.0 if t0 is None else seg(v, t0 + i * dur, 0.18)
        if p <= 0: continue
        dy = -40 * (1 - E(p))
        jx = tremor * math.sin(v * 9 + i) * i * 0.4
        s += f'<g opacity="{cl(p * 3):.3f}" transform="translate({jx:.2f} {dy:.2f})">{caixa_tenis(x, gy - i * h, w, h, CX_COR[i % 10])}</g>'
    return s


def vitamina(x, gy, sc=1.0):
    s = (f'<rect x="-10" y="-36" width="20" height="10" rx="3" fill="{AZUL}" stroke="{NOITE}" stroke-width="2.2"/>'
         f'<rect x="-13" y="-28" width="26" height="28" rx="7" fill="{BRANCO}" stroke="{NOITE}" stroke-width="2.4"/>'
         f'<rect x="-13" y="-20" width="26" height="12" fill="{LARANJA_V}" stroke="{NOITE}" stroke-width="1.8"/>'
         + text(0, -11, 'VIT', 7.5, 800, BRANCO, 'middle', 0.02))
    return em(x, gy, sc, s)


def whey(x, gy, sc=1.0):
    s = (f'<rect x="-22" y="-52" width="44" height="10" rx="4" fill="{VERMELHO}" stroke="{NOITE}" stroke-width="2.4"/>'
         f'<path d="M -20 -44 L 20 -44 L 22 0 L -22 0 Z" fill="{NOITE}" stroke="{NOITE}" stroke-width="2.4" stroke-linejoin="round"/>'
         f'<rect x="-21" y="-32" width="42" height="15" fill="{AMARELO_C}"/>'
         + text(0, -20.5, 'WHEY', 10, 800, NOITE, 'middle', 0.02))
    return em(x, gy, sc, s)


def relogio_icone(x, y, sc=1.0):
    s = (f'<rect x="-8" y="-24" width="16" height="48" rx="5" fill="{NOITE}"/>'
         f'<circle cx="0" cy="0" r="15" fill="{BRANCO}" stroke="{NOITE}" stroke-width="3"/>'
         f'<path d="M 0 0 L 0 -9 M 0 0 L 6 3" stroke="{AZUL}" stroke-width="2.6" stroke-linecap="round"/>')
    return em(x, y, sc, s)


def celular_mini(x, y, sc=1.0, glow=0.0):
    s = ''
    if glow > 0:
        s += f'<circle cx="0" cy="0" r="{14 + 10 * glow:.2f}" fill="{AMARELO_C}" opacity="{0.35 * glow:.3f}"/>'
    s += (f'<rect x="-8" y="-14" width="16" height="28" rx="3.5" fill="#10183A" stroke="{NOITE}" stroke-width="1.6"/>'
          f'<rect x="-6" y="-11" width="12" height="21" rx="2" fill="{LARANJA_V}"/>')
    return em(x, y, sc, s)


def check(x, y, p, ok=True):
    if p <= 0: return ''
    col = VERDE if ok else VERMELHO
    sym = (f'<path d="M -6 0 L -2 5 L 7 -5" stroke="{BRANCO}" stroke-width="3.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>' if ok
           else f'<path d="M -5 -5 L 5 5 M 5 -5 L -5 5" stroke="{BRANCO}" stroke-width="3.4" stroke-linecap="round"/>')
    s = f'<circle cx="2" cy="3" r="13" fill="{NOITE}"/><circle cx="0" cy="0" r="13" fill="{col}" stroke="{NOITE}" stroke-width="2.6"/>' + sym
    return grp(s, x, y, B(p))


def medalha_k(x, y, label, p, rot=0.0, r=17):
    if p <= 0: return ''
    md = (f'<path d="M -8 -30 L -3 -8 M 8 -30 L 3 -8" stroke="{AZUL}" stroke-width="4" stroke-linecap="round"/>'
          f'<circle cx="2" cy="6" r="{r}" fill="{NOITE}"/><circle cx="0" cy="4" r="{r}" fill="{AMARELO_C}" stroke="{NOITE}" stroke-width="2.6"/>'
          + text(0, 4 + r * 0.32, label, r * 0.78, 800, NOITE, 'middle', -0.04))
    return grp(md, x, y, B(p), rot=rot)


def confete(cx, cy, p, n=18, r=70, seed=3):
    if p <= 0 or p >= 1: return ''
    rnd = random.Random(seed)
    cols = [AMARELO_C, LARANJA_V, VERDE, CREME, '#8CCBEF']
    s = ''
    for i in range(n):
        a = rnd.uniform(-math.pi, 0)
        d = r * rnd.uniform(0.5, 1.0) * E(p)
        x = cx + math.cos(a) * d
        y = cy + math.sin(a) * d + 60 * p * p
        rot = rnd.uniform(0, 360) + 400 * p
        op = 1 - seg(p, 0.65, 0.35)
        s += f'<rect x="-3" y="-1.6" width="6" height="3.2" rx="1" fill="{cols[i % 5]}" transform="translate({x:.2f} {y:.2f}) rotate({rot:.1f})" opacity="{op:.3f}"/>'
    return s


def linhas_vel(x, y, p, n=3, col=CREME, op=0.6):
    if p <= 0: return ''
    s = ''
    for i in range(n):
        L = (30 + 12 * (i % 2)) * E(p)
        yy = y + i * 18
        xo = x - 8 * i
        s += f'<path d="M {xo - L:.2f} {yy:.2f} L {xo:.2f} {yy:.2f}" stroke="{col}" stroke-width="3" stroke-linecap="round" opacity="{op:.3f}"/>'
    return s


def chao(x0, x1, y, col=CREME, op=0.5):
    return f'<path d="M {x0} {y} L {x1} {y}" stroke="{col}" stroke-width="2.4" stroke-linecap="round" opacity="{op:.3f}"/>'


def pills_linha(y, itens, v):
    """pílulas lado a lado, centralizadas; itens = [(texto, t0, fill, cor)]."""
    gap = 8
    ws = [pill(0, 0, t_, 13, f_, c_, 800, 2.4, (3, 4))[1] for t_, _, f_, c_ in itens]
    x = 180 - (sum(ws) + gap * (len(ws) - 1)) / 2
    s = ''
    for (t_, t0, f_, c_), w_ in zip(itens, ws):
        s += tag(x + w_ / 2, y, t_, seg(v, t0 - 0.05, 0.4), f_, 13, c_)
        x += w_ + gap
    return s


# ------------------------------------------------------------------ cena 1: Maratonista triste, 30 medalhas e o máximo é 28 km
GY1, SC1 = 466, 0.64
BAR_X0, BAR_X1, BAR_Y = 76, 284, 524


def cena1(t, v):
    s = chao(70, 290, GY1 + 2)
    o = fala('mara', v)
    triste = 1 - 0.0
    s += em(180, GY1, SC1, mara(v, cara('triste', 'frown', o), 0.0, 30, M['trinta'] + 0.05))
    hy = GY1 - 292 * SC1
    s += bal(v, [(M['trinta'] - 0.08, M['maximo'] - 0.1, ['Trinta medalhas…']),
                 (M['maximo'] - 0.1, M['quero'] - 0.1, ['e meu máximo ainda', 'é *28* km.']),
                 (M['quero'] - 0.1, CENAS[0][2] - 0.1, ['Eu quero os *42.*'])], (184, GY1 - 292 * SC1 - 2), 186)
    # barra: 0 a 42 km, trava no 28
    pb = seg(v, M['maximo'] - 0.2, 0.4)
    if pb > 0:
        L = BAR_X1 - BAR_X0
        g = f'<rect x="{BAR_X0 + 2}" y="{BAR_Y - 5 + 3}" width="{L}" height="12" rx="6" fill="{NOITE}"/>'
        g += f'<rect x="{BAR_X0}" y="{BAR_Y - 5}" width="{L}" height="12" rx="6" fill="{CREME}" stroke="{NOITE}" stroke-width="2.4"/>'
        f = E(seg(v, M['maximo'] + 0.3, 1.1)) * 28 / 42
        trava = seg(v, M['vinte8'], 0.1) * (1 - seg(v, M['quero'] + 0.4, 0.3))
        f += trava * 0.025 * max(0, math.sin((v - M['vinte8']) * 9))
        g += f'<rect x="{BAR_X0 + 2.5}" y="{BAR_Y - 2.5}" width="{max(0, (L - 5) * f):.2f}" height="7" rx="3.5" fill="{LARANJA_V}"/>'
        # 42 no fim
        g += f'<path d="M {BAR_X1 - 1} {BAR_Y - 5} L {BAR_X1 - 1} {BAR_Y + 7}" stroke="{NOITE}" stroke-width="2"/>'
        s += grp(g, 0, 0, op=E(pb))
        s += text(BAR_X0, BAR_Y + 26, '0 km', 11, 800, CREME, 'middle', -0.02, op=E(pb))
        p42 = seg(v, M['quero'] - 0.05, 0.4)
        pul = 1 + 0.08 * max(0, math.sin((v - M['q42']) * 8)) * (seg(v, M['q42'] - 0.1, 0.2))
        s += tag(BAR_X1, BAR_Y + 28, '42 km', p42, AMARELO_C, 13, NOITE, pul)
        if p42 <= 0:
            s += text(BAR_X1, BAR_Y + 26, '42 km', 11, 800, CREME, 'middle', -0.02, op=E(pb))
        s += tag(BAR_X0 + (L - 5) * 28 / 42, BAR_Y - 24, '28 km', seg(v, M['vinte8'] - 0.05, 0.4), BRANCO, 13, AZUL)
    return s


# ------------------------------------------------------------------ cena 2: o Sonhador, só queria uma
def cena2(t, v):
    s = card(CX, CY, CW, CH, 'O Sonhador')
    o = fala('sonh', v)
    gy = PY + PH - 12
    inner = f'<path d="M {PX} {gy + 2} L {PX + PW} {gy + 2}" stroke="{AZUL}" stroke-width="2" opacity=".3"/>'
    inner += em(124, gy, 0.48, sonh(v, cara('arc', 'smile', o)))
    pm = seg(v, M['uma'] - 0.05, 0.45)
    if pm > 0:
        brilho = f'<circle cx="0" cy="4" r="{30 + 4 * math.sin(v * 4):.2f}" fill="{AMARELO_C}" opacity=".35"/>'
        inner += grp(brilho, 244, 404, B(pm))
        inner += medalha_k(244, 404, '5K', pm, 6 * math.sin(v * 2.4), 21)
    s += painel(PX, PY, PW, PH, inner)
    s += bal(v, [(M['eu_so'] - 0.08, M['correr5'] + 0.2, ['Eu só queria', '*uma.*'])], (124 + 30, gy - 214 * 0.48), 0, None, 14, lado='esq')
    s += linha_txt(CY + CH - 37, 'Correr 5 km', v, M['correr5'])
    s += linha_txt(CY + CH - 16, 'sem parar.', v, M['sem_parar1'] - 0.1, 15, LARANJA)
    return s


# ------------------------------------------------------------------ cena 3: comprei tudo! e sai correndo rápido demais
GY3, SC3 = 470, 0.56
X3 = 170
SPR0, SPR1 = M['compra_fim'] + 0.1, M['compra_fim'] + 0.85
X_STOP = 252


def _ps3(v):
    a = seg(v, SPR0, 0.08) * (1 - seg(v, SPR1 - 0.08, 0.08))
    return dict(k=a, T=0.3, Lland=40, Lpush=56, lift=60, heel=8, vel=260)


PS3 = Passada(SPR0 - 0.5, SPR1 + 1, _ps3)


def cena3(t, v):
    s = chao(40, 320, GY3 + 2)
    o = fala('sonh', v)
    some = seg(v, SPR0 - 0.15, 0.3)
    # compras
    g = torre(270, GY3, v, M['dez'] - 0.05)
    pv = seg(v, M['vitamina'] - 0.08, 0.4)
    pw = seg(v, M['whey'] - 0.08, 0.4)
    if pv > 0: g += grp(vitamina(56, GY3), 0, 0, B(pv), ox=56, oy=GY3)
    if pw > 0: g += grp(whey(100, GY3), 0, 0, B(pw), ox=100, oy=GY3)
    s += grp(g, 0, 30 * E(some), op=1 - some)
    s += grp(pills_linha(522, [('10 tênis', M['dez'], BRANCO, AZUL), ('vitamina', M['vitamina'], BRANCO, AZUL),
                                ('whey', M['whey'], BRANCO, AZUL)], v), 0, 0, op=1 - some)
    # Sonhador
    if v < SPR0:
        bra = E(seg(v, M['agora'] - 0.1, 0.3))
        s += em(X3, GY3, SC3, sonh(v, cara('arc', 'smile', o), mao=0.0))
    elif v < SPR1:
        x = X3 + PS3.dist(v) * SC3 * (X_STOP - X3) / max(1, PS3.dist(SPR1) * SC3)
        s += linhas_vel(x - 40, GY3 - 120, seg(v, SPR0, 0.15), 3, CREME, 0.7)
        s += em(x, GY3, SC3, Bs.boneco(PS3, v, cara='firme', gordo=True))
    else:
        cu = E(seg(v, SPR1, 0.35))
        dor = v > M['gemido'] - 0.05
        ca = 'dor' if dor else 'cansado'
        s += em(X_STOP, GY3, SC3, sonh(v, ca, mao=0.0, curva=0.9 * cu, outra='joelho', ofego=cu))
        ph = ((v - SPR1) / 1.1) % 1
        s += P.ar(X_STOP + 26, GY3 - 150, ph, 0.9)
        gp = ((v - SPR1) / 1.3) % 1
        s += P.gota(X_STOP + 4, GY3 - 176 + 20 * gp, 0.9, 1 - gp)
        s += P.pontada_fx(X_STOP + 14, GY3 - 34, seg(v, M['gemido'] - 0.05, 0.3), v, 20)
    s += bal(v, [(M['comprei'] - 0.08, M['agora'] - 0.1, ['Comprei *tudo!*']),
                 (M['agora'] - 0.1, SPR0, ['Agora eu sou', '*corredor!*'])], (X3 + 4, GY3 - 294 * SC3 - 2), X3 + 20)
    return s


# ------------------------------------------------------------------ cena 4: o Joelho reclama e o Corredor explica
GY4 = 468
J_IN = M['joel_fim'] + 0.1           # Corredor entra
X_CORR = 258


def _pc4(v):
    a = seg(v, J_IN - 0.05, 0.1) * (1 - seg(v, M['tenis_se'] - 0.2, 0.15))
    return dict(k=a, T=0.62, Lland=22, Lpush=30, lift=14, heel=6, vel=140)


PC4 = Passada(J_IN - 0.5, M['tenis_se'] + 1, _pc4)


def joelho(v, x, gy, w, feliz=False, q='joel'):
    o = fala(q, v)
    h = w * 1.37
    bob = -6 * o * abs(math.sin(v * 14))
    rot = 4 * o * math.sin(v * 17)
    a = art('joelho' if feliz else 'joelhoDor', x - w / 2, gy - h, w, h, v)
    return grp(a, 0, bob, 1 + 0.04 * o, rot=rot, ox=x, oy=gy)


def cena4(t, v):
    s = chao(40, 320, GY4 + 2)
    mv = E(seg(v, J_IN - 0.3, 0.6))
    jx = lerp(180, 104, mv)
    jw = lerp(132, 112, mv)
    feliz = v > M['joelho_nao'] + 0.3
    s += joelho(v, jx, GY4, jw, feliz)
    # Corredor chega andando e fala
    if v > J_IN - 0.1:
        dist_tot = PC4.dist(M['tenis_se'])
        xc = X_CORR + (PC4.dist(v) - dist_tot) * 0.56
        if v < M['tenis_se'] - 0.1:
            s += em(xc, GY4, 0.56, Bs.boneco(PC4, v, cara='firme'))
        else:
            o = fala('corr', v)
            s += em(X_CORR, GY4, 0.56, corr(v, cara('dot', 'smile', o)))
    jh = jw * 1.37
    s += bal(v, [(M['ei'] - 0.08, M['comprou'] - 0.1, ['*Ei!*']),
                 (M['comprou'] - 0.1, M['pra_mim'] - 0.1, ['Comprou dez tênis…']),
                 (M['pra_mim'] - 0.1, J_IN - 0.15, ['…e pra mim, *nada?*'])], (182, GY4 - 132 * 1.37 - 2), 182)
    s += bal(v, [(M['tenis_se'] - 0.08, M['joelho_nao'] - 0.08, ['Tênis se compra.']),
                 (M['joelho_nao'] - 0.08, CENAS[3][2] - 0.1, ['Tênis se compra.', '*Joelho, não.*'])],
             (X_CORR - 2, GY4 - 294 * 0.56 - 2), X_CORR - 40)
    pd = seg(v, M['devagar'] - 0.05, 0.4)
    s += tag(180, 522, 'Começa devagar.', pd, AMARELO_C, 15, NOITE, 1 + 0.03 * math.sin(v * 5) * seg(v, M['devagar'] + 0.4, 0.3))
    return s


# ------------------------------------------------------------------ cena 5: só o celular, e o app fala
SCR_W = 170
SRC_Y0, SRC_H = 88, 812
SC_IMG = SCR_W / 540
SCR_H = SRC_H * SC_IMG
ZOOM = M['cel_fim'] + 0.25
X5 = 112


def quadro(nome, v, t0):
    n = 450 if nome == 'jornada' else 120
    i = int(cl((v - t0) * 30, 0, n - 1))
    if nome == 'jornada': i = int(cl(60 + (v - t0) * 30, 0, n - 1))
    return f'/home/user/n42/app/{nome}/{i + 1:04d}.png'


def tela(nome, v, t0, sx, sy, dx=0.0):
    return (f'<image href="{quadro(nome, v, t0)}" x="{sx + dx:.2f}" y="{sy - SRC_Y0 * SC_IMG:.2f}" '
            f'width="{SCR_W}" height="{1170 * SC_IMG:.2f}" preserveAspectRatio="none"/>')


TELAS = [('corre', M['corre'] - 0.35), ('caminha', M['caminha'] - 0.15), ('jornada', M['se_corpo'] - 0.15)]


def celular(cx, cy, sc, v):
    if sc <= 0.001: return ''
    BZ = 4.5
    W_, H_ = SCR_W + 2 * BZ, SCR_H + 2 * BZ
    x0, y0 = -W_ / 2, -H_ / 2
    s = rrect(x0, y0, W_, H_, 24, '#10183A', NOITE, 2, (5, 6))
    sx, sy = x0 + BZ, y0 + BZ
    s += f'<clipPath id="cel"><rect x="{sx}" y="{sy}" width="{SCR_W}" height="{SCR_H:.2f}" rx="20"/></clipPath>'
    inner = ''
    for i, (nome, t0) in enumerate(TELAS):
        pin = IO(seg(v, t0, 0.4)) if i > 0 else 1.0
        pout = IO(seg(v, TELAS[i + 1][1], 0.4)) if i + 1 < len(TELAS) else 0.0
        if pin <= 0 or pout >= 1: continue
        inner += tela(nome, v, t0 + (0.4 if i else 0), sx, sy, SCR_W * (1 - pin) - SCR_W * pout)
    s += f'<g clip-path="url(#cel)">{inner}</g>'
    return grp(s, cx, cy, sc)


def cena5(t, v):
    s = ''
    o = fala('sonh', v)
    z = E(seg(v, ZOOM, 0.55))
    if z < 1:
        g = chao(40, 320, 472)
        cel = celular_mini(0, 0, 1, seg(v, M['so_cel'] - 0.05, 0.4) * (0.6 + 0.4 * math.sin(v * 6)))
        hand = f'<g transform="translate(66 -150) rotate(-12) scale(1.9)">{cel}</g>'
        g += em(X5, 470, 0.56, sonh(v, cara('arc', 'smile', o), mao=1.0, extra=hand))
        # relógio e dez tênis riscados
        for j, (yy, tt, draw) in enumerate(((300, M['sem_rel'], lambda: relogio_icone(258, 300, 1.15)),
                                            (392, M['sem_dez'], lambda: torre(258, 414, v, None, 4, 38, 11)))):
            p = seg(v, tt - 0.08, 0.4)
            if p <= 0: continue
            c_ = f'<circle cx="262" cy="{yy + 4}" r="34" fill="{NOITE}"/><circle cx="258" cy="{yy}" r="34" fill="{CREME}" stroke="{NOITE}" stroke-width="3"/>'
            c_ += draw()
            r = seg(v, tt + 0.35, 0.25)
            if r > 0:
                c_ += f'<path d="M 234 {yy + 24} L {234 + 48 * E(r):.2f} {yy + 24 - 48 * E(r):.2f}" stroke="{VERMELHO}" stroke-width="6" stroke-linecap="round"/>'
            g += grp(c_, 0, 0, B(p), ox=258, oy=yy)
            g += check(286, yy - 26, seg(v, tt + 0.4, 0.3), False)
        s += grp(g, 0, 20 * z, op=1 - z)
        s += bal(v, [(M['sem_rel'] - 0.08, M['sem_dez'] - 0.08, ['Sem relógio.']),
                     (M['sem_dez'] - 0.08, M['so_cel'] - 0.08, ['Sem dez tênis.']),
                     (M['so_cel'] - 0.08, ZOOM, ['Só o *celular.*'])], (X5 + 4, 470 - 294 * 0.56 - 2), X5 + 30)
    if z > 0:
        sx0, sy0 = X5 + 66 * 0.56, 470 - 150 * 0.56
        s += celular(lerp(sx0, 180, z), lerp(sy0, 352, z), lerp(0.12, 1.0, z), v)
        # o que o app fala, em pílulas embaixo do celular
        est = [(M['corre'], M['caminha'], 'Corre um pouco.'), (M['caminha'], M['sem_pressa'], 'Caminha.'),
               (M['sem_pressa'], M['se_corpo'], 'Sem pressa.'), (M['se_corpo'], M['plano_muda'], 'Se o corpo reclama,'),
               (M['plano_muda'], M['tudo_certo'], 'o plano muda.'), (M['tudo_certo'], M['segue'], 'Tudo certo?'),
               (M['segue'], CENAS[4][2], 'Segue.')]
        for a, b, txt in est:
            pin = seg(v, a - 0.08, 0.3)
            pout = seg(v, b - 0.06, 0.12)
            if pin <= 0 or pout >= 1: continue
            s += grp(pill(0, 0, txt, 15, AMARELO_C if txt in ('Segue.', 'o plano muda.') else BRANCO, NOITE if txt in ('Segue.', 'o plano muda.') else AZUL, 800, 2.6, (3, 4))[0],
                     180, 524, B(pin) * lerp(1, 0.8, pout), op=1 - pout)
    return s


# ------------------------------------------------------------------ cena 6: qual foi a parte mais difícil? calçar o tênis
GY6 = 498
X6C, X6S = 110, 250


def cena6(t, v):
    s = rrect(CX, 202, CW, 322, 22, BRANCO, NOITE, 3, (6, 7))
    s += f'<path d="M {CX + 18} {GY6 + 2} L {CX + CW - 18} {GY6 + 2}" stroke="{AZUL}" stroke-width="2" opacity=".3"/>'
    oc, os_ = fala('corr', v), fala('sonh', v)
    ri = v > M['calcar'] + 0.4
    s += em(X6C, GY6, 0.48, corr(v, cara('arc' if ri else 'dot', 'smile', max(oc, 0.5 * ri * abs(math.sin(v * 9))))))
    s += em(X6S, GY6, 0.48, sonh(v, cara('arc', 'smile', os_)))
    s += bal(v, [(M['e_ai'] - 0.08, M['risada'] - 0.1, ['E aí, qual foi a', 'parte mais *difícil?*'])],
             (X6C + 4, GY6 - 294 * 0.48 - 2), X6C + 46, None, 14)
    s += bal(v, [(M['risada'] - 0.05, M['calcar'] - 0.08, ['Ha ha ha!']),
                 (M['calcar'] - 0.08, CENAS[5][2] - 0.1, ['*Calçar* o tênis.'])], (X6S - 2, GY6 - 294 * 0.48 - 2), X6S - 30, None, 14)
    return s


# ------------------------------------------------------------------ cena 7: catorze semanas depois, chegada 5K
GY7 = 470
CHEGA = M['catorze_fim'] + 0.85     # rompe a fita
RUN7 = M['catorze_fim'] - 0.1


def _ps7(v):
    a = seg(v, RUN7, 0.1) * (1 - seg(v, CHEGA + 0.05, 0.15))
    return dict(k=a, T=0.5, Lland=30, Lpush=42, lift=36, heel=8, vel=330)


PS7 = Passada(RUN7 - 0.5, CHEGA + 1, _ps7)


def cena7(t, v):
    s = ''
    pa = seg(v, M['catorze_fim'] - 0.25, 0.35)
    if pa < 1:
        g = title(180, 262, [[('Catorze', AMARELO_C), ('semanas', CREME)], [('depois…', CREME)]], 30, v, M['catorze'] - 0.05, 0.22)
        n, x0, w_ = 14, 64, 232
        gap = 3
        bw = (w_ - gap * (n - 1)) / n
        for i in range(n):
            p = seg(v, M['catorze'] + 0.1 + i * 0.12, 0.2)
            if p <= 0: continue
            g += f'<rect x="{x0 + i * (bw + gap):.2f}" y="{400 - 30 * E(p):.2f}" width="{bw:.2f}" height="{30 * E(p):.2f}" rx="3" fill="{LARANJA_V if i < 13 else AMARELO_C}" stroke="{NOITE}" stroke-width="1.6"/>'
        g += text(x0, 420, 'Semana 1', 11, 800, CREME, 'start', -0.02, op=E(seg(v, M['catorze'] + 0.1, 0.3)))
        g += text(x0 + w_, 420, 'Semana 14', 11, 800, AMARELO_C, 'end', -0.02, op=E(seg(v, M['catorze'] + 1.7, 0.3)))
        s += grp(g, 0, -16 * E(pa), op=1 - pa)
    pb = seg(v, M['catorze_fim'] - 0.15, 0.45)
    if pb > 0:
        s += grp(chegada(t, v, pb), 0, 26)
    return s


def chegada(t, v, pb):
    s = ''
    if True:
        g = chao(30, 330, GY7 + 2)
        # pórtico da chegada
        for x in (54, 306):
            g += f'<path d="M {x} {GY7} L {x} 222" stroke="{CREME}" stroke-width="5" stroke-linecap="round"/>'
        g += rrect(62, 206, 236, 34, 10, BRANCO, NOITE, 2.6, (4, 5))
        g += text(180, 229, 'CHEGADA 5K', 17, 800, AZUL, 'middle', 0.02)
        s += grp(g, 0, -20 * (1 - E(pb)), op=E(pb))
        # fita
        fy = 396
        br = seg(v, CHEGA, 0.45)
        if br <= 0:
            s += f'<path d="M 56 {fy} L 304 {fy}" stroke="{VERMELHO}" stroke-width="4" stroke-linecap="round" opacity="{E(pb):.3f}"/>'
        elif br < 1:
            d = 110 * E(br)
            op = 1 - seg(br, 0.5, 0.5)
            s += (f'<path d="M 56 {fy} Q {110 - d * 0.2:.2f} {fy + 30 * br:.2f} {170 - d:.2f} {fy + 50 * br:.2f}" stroke="{VERMELHO}" stroke-width="4" fill="none" stroke-linecap="round" opacity="{op:.3f}"/>'
                  f'<path d="M 304 {fy} Q {250 + d * 0.2:.2f} {fy + 30 * br:.2f} {190 + d:.2f} {fy + 50 * br:.2f}" stroke="{VERMELHO}" stroke-width="4" fill="none" stroke-linecap="round" opacity="{op:.3f}"/>')
        # Sonhador correndo até a fita, depois comemorando
        if v < CHEGA + 0.15:
            d_tot = PS7.dist(CHEGA)
            x = 196 + (PS7.dist(v) - d_tot) * 0.52
            s += linhas_vel(x - 36, GY7 - 110, seg(v, RUN7 + 0.2, 0.3), 3, CREME, 0.55)
            s += em(x, GY7, 0.52, Bs.boneco(PS7, v, cara='feliz', gordo=True))
        else:
            sc_ = 0.86
            pin = seg(v, CHEGA + 0.15, 0.3)
            s += grp(festa_cheinho(t, v), 180 - 62 * sc_, GY7 - 140 * sc_ - 32 * sc_, sc_ * lerp(0.9, 1, B(pin)), ox=62 * sc_, oy=140 * sc_)
            s += medalha_k(198, GY7 - 96, '5K', seg(v, M['sem_parar2'] - 0.1, 0.4), 8 * math.sin(v * 3), 15)
        s += confete(180, 360, seg(v, CHEGA + 0.05, 1.7), 26, 120, 5)
        s += bal(v, [(M['cinco_k'] - 0.08, M['sem_parar2'] - 0.08, ['Cinco K!']),
                     (M['sem_parar2'] - 0.08, CENAS[6][2] - 0.1, ['Cinco K!', 'Sem *parar!*'])], (180, 332), 180)
    return s


# ------------------------------------------------------------------ cena 8: Maratonista aplaude, cada um tem o seu 42K
GY8 = 470
XM8, XS8 = 106, 254


def cena8(t, v):
    s = palco(XM8, 404, 66, B(seg(v, CENAS[7][1] - 0.1, 0.45)))
    s += palco(XS8, 404, 66, B(seg(v, CENAS[7][1], 0.45)))
    om = fala('mara', v)
    pal = E(seg(v, M['cinco_pra'] - 0.3, 0.3)) * (1 if om < 0.15 or True else 0)
    bate = pal * (1 - 0.6 * (om > 0.2))
    s += em(XM8, GY8, 0.46, mara(v, cara('arc', 'smile', om), pal, 30))
    med = f'<g transform="translate(6 -150) scale(2.1)">{medalha_k(0, 0, "5K", 1.0, 6 * math.sin(v * 2.2), 15)}</g>'
    s += em(XS8, GY8, 0.46, sonh(v, cara('arc', 'smile', 0.0), extra=med))
    s += bal(v, [(M['cinco_pra'] - 0.08, M['q42_pra'] - 0.08, ['*5* pra você,']),
                 (M['q42_pra'] - 0.08, M['cada'] - 0.12, ['*5* pra você,', '*42* pra mim.'])], (XM8 + 4, GY8 - 292 * 0.46 - 2), XM8 + 30)
    pc = seg(v, M['cada'] - 0.1, 0.3)
    if pc > 0:
        s += title(180, 206, [[('Cada', CREME), ('um', CREME), ('tem', CREME)], [('o', CREME), ('seu', CREME), ('42K.', AMARELO_C)]], 30, v, M['cada'] - 0.1, 0.17)
    s += tag(XM8, 500, '42 km', seg(v, M['cada'] + 0.9, 0.4), AMARELO_C, 13, NOITE)
    s += tag(XS8, 500, '5 km', seg(v, M['cada'] + 1.1, 0.4), AMARELO_C, 13, NOITE)
    return s


# ------------------------------------------------------------------ fecho: logo, qual é o seu 42K, os quatro e o botão
DYF = 18
GYF = 446 + DYF
BTN_Y = 498 + DYF


def botao():
    fs = 14
    lw = tw('Começar hoje', fs, 800, -0.02)
    aw = 12
    bw_ = lw + 7 + aw + 36
    bt = rrect(-bw_ / 2, -17, bw_, 34, 17, BTN, NOITE, 2.4, (3, 4))
    x0 = -bw_ / 2 + 18
    bt += text(x0, 5, 'Começar hoje', fs, 800, BTN_TXT, 'start', -0.02)
    ax_ = x0 + lw + 7
    bt += (f'<path d="M {ax_:.2f} 0 L {ax_ + aw:.2f} 0 M {ax_ + aw - 4.5:.2f} -4.5 L {ax_ + aw:.2f} 0 L {ax_ + aw - 4.5:.2f} 4.5" '
           f'fill="none" stroke="{BTN_TXT}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>')
    return bt


def fecho(t, v):
    s = logo(180, 92 + DYF, 30, t=v, t0=FECHO + 0.05)
    pq = seg(v, M['alguem'] - 0.3, 0.25)
    if pq < 1:
        s += grp(title(180, 214 + DYF, [[('Qual', CREME), ('é', CREME), ('o', CREME), ('seu', CREME), ('42K?', AMARELO_C)]], 24, v, M['qual'] - 0.05, 0.12),
                 0, -10 * E(pq), op=1 - pq)
    s += chao(36, 324, GYF + 2)
    pin = [seg(v, M['qual'] + 0.3 + i * 0.14, 0.45) for i in range(4)]
    s += grp(joelho(v, 58, GYF, 54, True, 'x'), 0, 0, B(pin[0]), ox=58, oy=GYF)
    s += grp(em(120, GYF, 0.38, mara(v, cara('arc', 'smile', 0.0), 0.0, 30)), 0, 0, B(pin[1]), ox=120, oy=GYF)
    s += grp(em(184, GYF, 0.38, corr(v, cara('arc', 'smile', 0.0))), 0, 0, B(pin[2]), ox=184, oy=GYF)
    o = fala('sonh', v)
    s += grp(em(246, GYF, 0.4, sonh(v, cara('arc', 'smile', o))), 0, 0, B(pin[3]), ox=246, oy=GYF)
    s += torre(304, GYF, v, M['alguem'] - 0.1, 10, 34, 10, 0.05)
    s += bal(v, [(M['alguem'] - 0.08, 999, ['Alguém quer um tênis?', 'Quase *sem uso.*'])], (248, GYF - 294 * 0.4 - 2), 210)
    tb = M['comeca'] - 0.1
    pb = seg(v, tb, 0.5)
    pulse = 1 + 0.035 * max(0, math.sin((v - tb - 0.6) * 4.2)) if v > tb + 0.6 else 1
    s += grp(botao(), 180, BTN_Y, B(pb) * pulse)
    return s


FUN = {'s1': cena1, 's2': cena2, 's3': cena3, 's4': cena4, 's5': cena5, 's6': cena6, 's7': cena7, 's8': cena8, 'fecho': fecho}


def mini(op=1.0, dy=0.0):
    if op <= 0: return ''
    return f'<g opacity="{op:.3f}">{logo(180, 96 + dy, 23, AMARELO_C, sw=2)}</g>'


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
    out.append(mini(mop, mdy))
    if prev != kind:
        p = E(seg(v, CENAS[cur][1] - 0.15, 0.6))
        out.append(f'<clipPath id="wp"><circle cx="{WIPE_C[0]}" cy="{WIPE_C[1]}" r="{430 * p:.2f}"/></clipPath>')
        out.append(f'<g clip-path="url(#wp)">{bg(kind)}{mini(mop, mdy)}</g>')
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
