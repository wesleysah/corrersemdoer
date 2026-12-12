"""Motion 'Correr no calor: Lampião e o sol' (Correr Sem Doer). Amarelo e laranja intercalados, chapados.
Parte 1 (humor): Lampião em Mossoró, 1927, e o Sonhador querendo correr ao meio-dia.
Parte 2 (educativo): horário, roupa, água e ritmo, sinais de alerta. Fecho com a tela 'Quais 3 dias' do app.
Regras da casa: Sonhador (laranja) só em fundo amarelo; Corredor (amarelo) só em fundo laranja; Lampião em fundo
amarelo ou no disco do sol. Cada quadro é função pura do tempo. v = tempo do vídeo sem o OFF."""
import sys, math, json
sys.path.insert(0, '/home/user/calor/tools')
from lib import *
import base as Bs
import pecas as P
import desenho as D
import lampiao as L
import canela as C
import props_calor as PC
from tl_calor import M, FIM

Bs.FONES = True
Bs.ETIQUETA = True

OFF = 0.25
DUR = OFF + FIM + 0.25
ENV = json.load(open('/home/user/calor/aud/tl.json'))['env']

AMA, LAR = AMARELO, LARANJA          # #F6DD2B e #E24A15
COR = {'Y': (NOITE, LARANJA), 'L': (CREME, AMARELO_C)}
FECHO = M['nocsd'] - 0.15
CENAS = [('s1', -1.0, M['correndo'] - 0.15, 'Y'),
         ('s2', M['correndo'] - 0.15, M['meiodia'] - 0.15, 'L'),
         ('s3', M['meiodia'] - 0.15, M['asfalto'] - 0.2, 'Y'),
         ('s3b', M['asfalto'] - 0.2, M['corri'] - 0.18, 'Y'),
         ('s4', M['corri'] - 0.18, M['promocao'] - 0.15, 'L'),
         ('s5', M['promocao'] - 0.15, M['sede'] - 0.15, 'Y'),
         ('s6', M['sede'] - 0.15, M['ese'] - 0.15, 'L'),
         ('s7', M['ese'] - 0.15, M['lampiao_s'] - 0.15, 'Y'),
         ('s8', M['lampiao_s'] - 0.15, FECHO, 'L'),
         ('fecho', FECHO, 999, 'Y')]
CN = {c[0]: c for c in CENAS}
MINI_TOP = 110
DY = 8
TOP = 196
GY = 522


def k(t):
    return t - OFF


def fala(q, v):
    e = ENV[q]
    i = int((v + OFF) * 30)
    if i < 0 or i >= len(e): return 0.0
    return cl((e[i] - 0.12) / 0.6)


def bg(kind):
    return f'<rect x="-10" y="-10" width="{W + 20}" height="{H + 20}" fill="{AMA if kind == "Y" else LAR}"/>'


# ------------------------------------------------------------------ texto
def fit(lines, size, maxw=292):
    sp = lambda sz: tw(' ', sz, 800) - 0.045 * sz
    wmax = max(sum(tw(t, size, 800, -0.045) for t, _ in ln) + sp(size) * (len(ln) - 1) for ln in lines)
    return min(size, size * maxw / wmax), wmax


def tit(v, t0, t1, lines, kind, size=27, top=TOP, times=None):
    if v < t0 - 0.05 or v > t1 + 0.05: return ''
    c, ac = COR[kind]
    L_ = [[(w_.strip('*'), ac if w_.startswith('*') else c) for w_ in ln] for ln in lines]
    sz, _ = fit(L_, size)
    out = ''
    for li, ln in enumerate(L_):
        base = top + sz * 0.80 + li * sz * 1.12
        a = times[li] if times else t0 + li * 0.25
        prog = [seg(v, a + i * 0.08, 0.3) for i in range(len(ln))]
        out += words_line(180, base, ln, sz, 800, -0.045, prog)
    po = seg(v, t1 - 0.25, 0.25)
    return grp(out, 0, -8 * E(po), op=1 - po)


def linha_larg(words, size):
    return sum(tw(t, size, 800, -0.045) for t in words) + (tw(' ', size, 800) - 0.045 * size) * (len(words) - 1)


def selo(x, y, ok, p, r=13):
    if p <= 0: return ''
    return grp(badge(0, 0, ok, r, 2.6), x, y, B(p), rot=-8 * (1 - E(p)))


def cartao(x, y, w_, h_, inner, cid, fill=CREME):
    s = f'<rect x="{x + 5:.2f}" y="{y + 6:.2f}" width="{w_:.2f}" height="{h_:.2f}" rx="18" fill="{NOITE}"/>'
    s += f'<clipPath id="{cid}"><rect x="{x:.2f}" y="{y:.2f}" width="{w_:.2f}" height="{h_:.2f}" rx="18"/></clipPath>'
    s += f'<rect x="{x:.2f}" y="{y:.2f}" width="{w_:.2f}" height="{h_:.2f}" rx="18" fill="{fill}"/>'
    s += f'<g clip-path="url(#{cid})">{inner}</g>'
    s += f'<rect x="{x:.2f}" y="{y:.2f}" width="{w_:.2f}" height="{h_:.2f}" rx="18" fill="none" stroke="{NOITE}" stroke-width="3"/>'
    return s


def btxt(lines, size, times=None, v=0.0, cor=NOITE, ac=LARANJA, lh=1.25):
    """texto do balão, centrado em (0,0). lines: listas de palavras, * = destaque. times: entrada de cada linha."""
    n = len(lines)
    out = ''
    for li, ln in enumerate(lines):
        words = [(w_.strip('*'), ac if w_.startswith('*') else cor) for w_ in ln]
        base = (li - (n - 1) / 2) * size * lh + size * 0.36
        prog = None
        if times:
            prog = [seg(v, times[li] + i * 0.06, 0.25) for i in range(len(words))]
        out += words_line(0, base, words, size, 800, -0.03, prog)
    return out


BAL_ESC = 0.8   # regra dele (12/12): balão é só complemento da narração, então pequeno e com letra menor


def balao(v, t0, t1, x, y, w_, h_, tail, lines, size=14, times=None):
    """balão de fala justo ao texto. (x,y,w_,h_) é a área máxima: o balão encolhe para o tamanho do texto,
    fica centrado nessa área na horizontal e mantém a base (perto de quem fala)."""
    p = B(seg(v, t0, 0.32)) * (1 - seg(v, t1, 0.25))
    if p <= 0.001: return ''
    fs = size * BAL_ESC
    sp = tw(' ', fs, 800) - 0.03 * fs
    lw = max(sum(tw(w.strip('*'), fs, 800, -0.03) for w in ln) + sp * (len(ln) - 1) for ln in lines)
    nw = lw + 26
    nh = len(lines) * fs * 1.25 + 13
    nx = cl(x + w_ / 2 - nw / 2, 22, W - 22 - nw)
    ny = y + h_ - nh
    inner = f'<g transform="translate({nx + nw / 2:.2f} {ny + nh / 2:.2f})">{btxt(lines, fs, times, v)}</g>'
    return Bs.balao_fala(nx, ny, nw, nh, tail, inner, p)


def entra(v, t0, d=0.4):
    return B(seg(v, t0, d))


def chao(x0, x1, y, op=0.5):
    return f'<path d="M {x0} {y} L {x1} {y}" stroke="{NOITE}" stroke-width="3" stroke-linecap="round" opacity="{op:.3f}"/>'


def gotas_cabeca(x, y, sc, v, op=1.0):
    """gotas de suor voando da cabeça (x,y = centro da cabeça na tela)."""
    s = ''
    for i in range(3):
        q = (v * 1.3 + i / 3) % 1
        d = 1 if i % 2 == 0 else -1
        gx = x + d * (30 + 26 * q) * sc * 2
        gy = y - 20 * sc * 2 + 40 * q * q * sc * 2 - 10
        s += P.gota(gx, gy, 1.2, op * (1 - q))
    return s


# ------------------------------------------------------------------ s1: 1927, Lampião chega em Mossoró
ANDA = dict(k=1, T=0.95, Lland=20, Lpush=26, lift=12, heel=6, vel=105)
PAS1 = Bs.Passada(-1.5, 6.0, lambda v: ANDA)
X_PARA = 150


def x_lamp1(v):
    return -40 + (X_PARA + 40) * IO(seg(v, -0.6, M['mossoro'] + 0.1))


def cena1(t, v):
    s = ''
    gy = 505
    s += chao(24, 336, gy)
    # placa da cidade
    pp = entra(v, M['mossoro'] - 0.1, 0.45)
    if pp > 0:
        s += grp(PC.placa(0, 0, 'MOSSORÓ', 1.0, 'RN'), 280, gy, pp, ox=0, oy=0)
    xl = x_lamp1(v)
    para = v >= M['mossoro'] + 0.1
    sc = 0.54
    if not para:
        s += PC.poeira(xl - 10, gy - 2, v, 0.8)
        s += grp(L.corre(PAS1, v, 'bravo', 0.0, 0), xl, gy, sc)
    else:
        pf = seg(v, M['mossoro'] + 0.1, 0.25)
        s += grp(L.frente('bravo'), xl, gy, sc * (1 + 0.06 * math.sin(math.pi * pf)))
    # títulos
    s += tit(v, -0.25, M['bando'] - 0.15, [['Junho'], ['de', '*1927*']], 'Y', 40, 168, times=[-0.25, 0.15])
    s += tit(v, M['bando'] - 0.05, 99, [['O', 'bando', 'de', '*Lampião*'], ['chegou', 'em', '*Mossoró...*']], 'Y', 27, 176,
             times=[M['bando'] - 0.05, M['mossoro'] - 0.05])
    return s


# ------------------------------------------------------------------ s2: ...e saiu correndo (do sol)
FOGE = dict(k=1, T=0.5, Lland=30, Lpush=44, lift=40, heel=8, vel=340)
PAS2 = Bs.Passada(4.0, 14.0, lambda v: FOGE)


def cena2(t, v):
    s = ''
    cx, cy = 180, 410
    ps = entra(v, CN['s2'][1] + 0.05, 0.5)
    s += grp(PC.sol(cx, cy, 100, v, None, 14, 14), 0, 0, ps, ox=cx, oy=cy)
    gy, sc = 500, 0.5
    s += Bs.chao_corre(96, 264, gy, PAS2.dist(v) * sc, 1.0, NOITE, 26)
    s += PC.ondas(180, gy - 8, 150, v, 4, 30, 0.5)
    s += PC.poeira(170, gy - 2, v, 0.9, 1)
    s += grp(L.corre(PAS2, v, 'cansado', 1.0, -14), 180, gy, sc)
    s += gotas_cabeca(180, gy - 0.5 * 236, sc, v, 1.0)
    # título e balão
    s += tit(v, M['correndo'] - 0.1, M['oxe'] - 0.2, [['...e', 'saiu', '*correndo.*']], 'L', 30)
    tail = (188, 330)
    s += balao(v, M['oxe'] - 0.12, M['mas'] - 0.18, 26, 200, 308, 64, tail,
               [['Ôxe,', 'Mossoró', 'me', 'botou'], ['pra', '*correr,*']], 15.5, [M['oxe'], M['botou'] + 0.9])
    s += balao(v, M['mas'] - 0.08, M['lam1_fim'] + 0.3, 26, 200, 308, 64, tail,
               [['mas', 'não', 'foi', 'outra', 'coisa', 'não,'], ['foi', 'só', 'esse', '*sol', '*quente.*']], 15.5,
               [M['mas'], M['sol_quente']])
    return s


# ------------------------------------------------------------------ s3: meio-dia, 35 °C
SON_X, LAM_X = 104, 262


def cena3(t, v):
    s = ''
    s += chao(24, 336, GY)
    s += PC.ondas(180, GY - 8, 260, v, 6, 30, 0.45)
    # Sonhador animado, pronto pra correr
    son = P.parado(v, 'feliz', True, 0.0, 0.0, 0.0, outra='solta')
    s += grp(son, SON_X, GY, 0.5)
    s += gotas_cabeca(SON_X, GY - 120, 0.5, v, 0.8 * seg(v, M['son1_fim'], 1.0))
    # Lampião chega pela direita
    pl = E(seg(v, M['son1_fim'] - 0.1, 0.55))
    if pl > 0:
        s += grp(L.frente('cansado', 0.8), LAM_X + 160 * (1 - pl), GY, 0.48)
    # título
    s += tit(v, M['meiodia'] - 0.1, 99, [['Meio-dia,', '*35', '°C.*']], 'Y', 30, TOP)
    # sol bravo no canto
    s += grp(PC.sol(0, 0, 17, v, 'bravo', 10, 30), 320, 172, entra(v, M['sol_massa'], 0.4))
    s += balao(v, M['meiodia'] - 0.12, M['son1_fim'] + 0.2, 22, 282, 214, 58, (118, 372),
               [['Meio-dia', 'em', 'ponto,', 'rapaz!'], ['*Sol', '*massa*', 'pra', 'correr!']], 13.5,
               [M['meiodia'], M['sol_massa']])
    s += balao(v, M['rapaz_l'] - 0.12, M['lam2_fim'] + 0.3, 128, 282, 210, 58, (258, 366),
               [['Rapaz...', 'nem', 'eu'], ['tive', '*coragem', '*disso.*']], 14,
               [M['rapaz_l'], M['coragem']])
    return s


# ------------------------------------------------------------------ s3b: asfalto fritando ovo
def cena3b(t, v):
    s = ''
    x0, y0, w_, h_ = 36, 274, 288, 232
    inner = f'<rect x="{x0}" y="{y0}" width="{w_}" height="{h_}" fill="#FFF3C4"/>'
    inner += PC.sol(x0 + w_ - 40, y0 + 46, 22, v, None, 10, 20)
    ay = y0 + 150
    inner += f'<rect x="{x0}" y="{ay}" width="{w_}" height="{h_}" fill="{PC.ASF}" stroke="{NOITE}" stroke-width="3"/>'
    for i in range(5):
        xx = x0 + 10 + ((i * 70 - v * 20) % (w_ + 40)) - 20
        inner += f'<rect x="{xx:.2f}" y="{ay + 36}" width="34" height="6" rx="3" fill="{AMARELO_C}" opacity="0.9"/>'
    inner += PC.ondas(x0 + w_ / 2, ay - 6, w_ - 60, v, 6, 34, 0.6)
    po = entra(v, M['asfalto'] + 0.6, 0.45)
    inner += grp(PC.ovo(0, 0, 1.0, v), 236, ay + 14, 1.35 * po)
    inner += art('joelhoDor', x0 + 8, y0 + 40, 118, 138, t)
    s += cartao(x0, y0, w_, h_, inner, 'asf')
    s += balao(v, M['asfalto'] - 0.12, M['joe1_fim'] + 0.3, 26, TOP - 4, 308, 62, (98, 318),
               [['O', 'asfalto', 'tá', '*fritando', '*ovo,*'], ['e', 'quem', 'paga', 'a', 'conta', '*sou', '*eu.*']], 15,
               [M['asfalto'], M['paga']])
    return s


# ------------------------------------------------------------------ s4: horário
COR_X = 90


def cena4(t, v):
    s = ''
    s += chao(24, 336, GY)
    explica = v > M['maxima'] - 0.2
    cor = P.parado(v, 'firme' if explica else 'feliz', False, 0.0, 0.0, 0.0, outra='solta')
    s += grp(cor, COR_X, GY, 0.5)
    # café na mão (sai quando ele começa a explicar)
    pc = 1 - seg(v, M['maxima'] - 0.3, 0.3)
    if pc > 0:
        s += grp(PC.xicara(0, 0, 1.0, v), COR_X + 24, GY - 56, 0.62 * entra(v, M['cafe'] - 0.1, 0.35) * pc)
    # fase A: relógio 5h30
    pa = entra(v, M['corri'] + 0.2, 0.45) * (1 - seg(v, M['maxima'] - 0.25, 0.3))
    if pa > 0:
        r_ = PC.relogio_h(0, 0, 34, 5, 30)
        lb, _ = pill(0, 58, '5h30', 14, BRANCO, NOITE, 800, 2.6, (3, 4))
        s += grp(r_ + lb, 262, 360, pa)
    s += balao(v, M['corri'] - 0.12, M['cor1_fim'] - 9.0 + 0.1 if False else M['maxima'] - 0.25, 22, 268, 222, 58, (104, 372),
               [['Eu', 'corri', 'às', '*5h30*'], ['e', 'já', 'tomei', 'até', '*café.*']], 14, [M['corri'], M['cafe'] - 0.6])
    # fase B: termômetro
    pb = entra(v, M['maxima'] - 0.1, 0.45) * (1 - seg(v, M['cedinho'] - 0.35, 0.3))
    if pb > 0:
        niv = lerp(0.25, 0.88, IO(seg(v, M['graus'] - 0.3, 1.0)))
        s += grp(PC.termometro(0, 0, 150, niv, 1.0), 262, 486, pb, ox=0, oy=0)
        pt, _ = pill(0, 0, '35 °C', 16, VERMELHO, BRANCO, 800, 2.8, (3, 4))
        s += grp(pt, 262, 300, entra(v, M['graus'] + 0.2, 0.35) * pb)
    s += tit(v, M['maxima'] - 0.1, M['inverno'] - 0.15, [['Máxima', 'de', '*35', '°C*'], ['de', '*setembro*', 'a', '*novembro.*']], 'L',
             times=[M['maxima'] - 0.1, M['setembro'] - 0.1])
    s += tit(v, M['inverno'] - 0.05, M['cedinho'] - 0.2, [['E', 'o', 'inverno'], ['também', 'é', '*quente.*']], 'L',
             times=[M['inverno'] - 0.05, M['inverno'] + 0.7])
    # fase C: cedinho ou fim da tarde
    s += tit(v, M['cedinho'] - 0.1, 99, [['Corre', '*cedinho*'], ['ou', 'no', '*fim', 'da', '*tarde.*']], 'L',
             times=[M['cedinho'] - 0.1, M['tarde'] - 0.2])
    p1 = entra(v, M['cedinho'] + 0.1, 0.4)
    p2 = entra(v, M['tarde'] - 0.05, 0.4)
    if p1 > 0:
        s += grp(PC.nascer(0, 0, 1.0, v) + pill(0, 50, 'cedinho', 12, BRANCO, NOITE, 800, 2.4, (3, 3))[0], 262, 318, p1)
    if p2 > 0:
        s += grp(PC.nascer(0, 0, 1.0, v, por=True) + pill(0, 50, 'fim da tarde', 12, BRANCO, NOITE, 800, 2.4, (3, 3))[0], 262, 436, p2)
    return s


# ------------------------------------------------------------------ s5: roupa
def cena5(t, v):
    s = ''
    s += chao(24, 336, GY)
    son = P.parado(v, 'cansado', True, 0.0, 0.0, 0.3, camisa='#232A4A', outra='solta', extra=PC.moletom())
    s += grp(son, 100, GY, 0.5)
    s += gotas_cabeca(100, GY - 120, 0.5, v, 1.0)
    s += PC.ondas(100, GY - 160, 60, v, 3, 26, 0.5)
    s += grp(PC.etiqueta_prom(0, 0), 132, GY - 78, entra(v, M['promocao'] + 0.2, 0.35))
    s += balao(v, M['promocao'] - 0.12, M['son2_fim'] + 0.25, 22, 250, 184, 40, (104, 340),
               [['Tava', 'na', '*promoção.*']], 15)
    s += selo(160, GY - 120, False, seg(v, M['roupa'] - 0.05, 0.4), 15)
    s += tit(v, M['roupa'] - 0.1, 99, [['Roupa', '*leve', 'e', '*clara,*'], ['boné', 'e', '*protetor.*']], 'Y',
             times=[M['roupa'] - 0.1, M['bone'] - 0.1])
    for i, (fn, key) in enumerate(((PC.camiseta(0, 0, 0.95, BRANCO), 'roupa'), (PC.bone(-8, 4, 0.95), 'bone'), (PC.protetor(0, 0, 0.95), 'protetor'))):
        a = M[key] + (0.45 if key == 'roupa' else 0.0)
        y = 304 + i * 80
        s += grp(fn, 256, y, entra(v, a - 0.05, 0.4))
        s += selo(306, y - 16, True, seg(v, a + 0.25, 0.4), 11)
    return s


# ------------------------------------------------------------------ s6: água e ritmo
def cena6(t, v):
    s = ''
    # fase A: Sonhador (no cartão amarelo) acha que água é só quando der sede
    pin = E(seg(v, CN['s6'][1] + 0.05, 0.45))
    pout = seg(v, M['bebe'] - 0.35, 0.3)
    if pout < 1:
        cx0, cy0, cw, ch = 70, 270, 220, 236
        inner = f'<rect x="{cx0}" y="{cy0}" width="{cw}" height="{ch}" fill="{AMA}"/>'
        inner += chao(cx0 + 20, cx0 + cw - 20, cy0 + ch - 24)
        son = P.parado(v, 'feliz', True, 0.0, 0.0, 0.0, outra='solta')
        inner += grp(son, cx0 + 92, cy0 + ch - 24, 0.5)
        inner += grp(P.garrafa(0, 0, 1.0, 0, 0.9), cx0 + 176, cy0 + ch - 54, 1.0)
        card = cartao(cx0, cy0, cw, ch, inner, 'sede', AMA)
        card += P.carimbo(cx0 + cw - 44, cy0 + 2, 'ATRASOU', seg(v, M['atrasou'] + 0.05, 0.35), -10, 22)
        s += grp(card, 0, 24 * (1 - pin), lerp(0.92, 1, pin) * (1 - 0.15 * pout), ox=180, oy=388, op=1 - pout)
    s += balao(v, M['sede'] - 0.12, M['son3_fim'] + 0.2, 40, TOP - 2, 280, 44, (166, 268),
               [['Água', 'só', 'quando', 'der', '*sede.*']], 16)
    s += tit(v, M['atrasou'] - 0.08, M['bebe'] - 0.15, [['Aí', 'já', '*atrasou.*']], 'L', 30)
    # fase B: antes, durante e depois
    s += tit(v, M['bebe'] - 0.1, M['nocalor'] - 0.15, [['Bebe', 'água', '*antes,*'], ['*durante*', 'e', '*depois.*']], 'L',
             times=[M['bebe'] - 0.1, M['durante'] - 0.1])
    pB = 1 - seg(v, M['nocalor'] - 0.3, 0.3)
    if pB > 0 and v > M['bebe'] - 0.2:
        for i, (key, lab, niv) in enumerate((('antes', 'antes', 1.0), ('durante', 'durante', 0.6), ('depois', 'depois', 0.3))):
            x = 84 + i * 96
            p = entra(v, M[key] - 0.05, 0.4) * pB
            if p <= 0: continue
            s += grp(P.garrafa(0, 0, 1.0, 0, niv) + pill(0, 56, lab, 12.5, BRANCO, NOITE, 800, 2.4, (3, 3))[0], x, 400, 1.35 * p)
    # fase C: no calor, diminui o ritmo
    s += tit(v, M['nocalor'] - 0.1, 99, [['No', 'calor,', '*diminui*'], ['o', 'ritmo.']], 'L',
             times=[M['nocalor'] - 0.1, M['diminui'] + 0.2])
    pC = entra(v, M['nocalor'] - 0.05, 0.45)
    if pC > 0 and v > M['nocalor'] - 0.2:
        q = IO(seg(v, M['diminui'] + 0.1, 0.9))
        val = lerp(0.86 + 0.03 * math.sin(v * 9), 0.32, q)
        s += grp(D.velocimetro(0, 0, 74, val, 1.0, 'ritmo'), 180, 436, pC)
        s += grp(PC.sol(0, 0, 20, v, 'bravo', 10, 30), 292, 326, pC)
        pl, _ = pill(0, 0, 'o mesmo passo cansa mais', 12.5, BRANCO, NOITE, 800, 2.6, (3, 4))
        s += grp(pl, 180, 486, entra(v, M['passo'] + 0.1, 0.4))
    return s


# ------------------------------------------------------------------ s7: sinais de alerta
Y192_T, Y192 = 256, 430   # tela do 192: texto em 3 linhas e pílula mais perto, bloco centralizado
SINAIS = [('tontura', 'tontura'), ('enjoo', 'enjoo'), ('cabeca', 'dor de cabeça'), ('caibra', 'cãibra')]


def cena7(t, v):
    s = ''
    sai = seg(v, M['para'] - 0.3, 0.35)
    if sai < 1:
        s += grp(art('joelhoDor', 24, 322, 140, 200, t), -160 * IO(sai), 0)
        for i, (key, lab) in enumerate(SINAIS):
            p = entra(v, M[key] - 0.05, 0.35)
            if p <= 0: continue
            pl, _ = pill(0, 0, lab, 14, BRANCO, NOITE, 800, 2.6, (3, 4))
            s += grp(pl, 256 + 160 * IO(sai), 300 + i * 56, p, rot=(-3 if i % 2 else 3) * (1 - E(p)))
    s += tit(v, M['ese'] - 0.1, M['para'] - 0.15, [['E', 'se', 'bater...?']], 'Y', 30)
    # para na hora: sombra e água
    s += tit(v, M['para'] - 0.1, M['melhorar'] - 0.15, [['Para', 'na', 'hora:'], ['*sombra*', 'e', '*água.*']], 'Y',
             times=[M['para'] - 0.1, M['sombra'] - 0.1])
    pB = 1 - seg(v, M['melhorar'] - 0.3, 0.3)
    if pB > 0 and v > M['para']:
        s += grp(PC.guarda_sol(0, 0, 1.0), 122, 404, 1.5 * entra(v, M['para'] + 0.35, 0.4) * pB)
        s += grp(P.garrafa(0, 0, 1.0, 0, 0.85), 244, 414, 1.6 * entra(v, M['agua'] - 0.05, 0.4) * pB)
    s += tit(v, M['melhorar'] - 0.1, M['confusao'] - 0.15, [['Não', 'melhorou?'], ['Procura', '*atendimento.*']], 'Y',
             times=[M['melhorar'] - 0.1, M['procura'] - 0.1])
    pC = entra(v, M['procura'] - 0.05, 0.4) * (1 - seg(v, M['confusao'] - 0.3, 0.3))
    if pC > 0:
        s += grp(PC.cruz(0, 0, 1.0), 180, 410, 1.8 * pC)
    s += tit(v, M['confusao'] - 0.1, 99, [['Confusão'], ['ou', 'desmaio'], ['é', '*emergência.*']], 'Y', 34, Y192_T,
             times=[M['confusao'] - 0.1, M['confusao'] + 0.45, M['emergencia'] - 0.1])
    pD = entra(v, M['liga'] - 0.1, 0.45)
    if pD > 0:
        fs = 30
        lw = tw('Liga 192', fs, 800, -0.03)
        ww, hh = lw + 92, 70
        pl = rrect(-ww / 2, -hh / 2, ww, hh, hh / 2, VERMELHO, NOITE, 3.4, (5, 6))
        pl += f'<circle cx="{-ww / 2 + 38:.2f}" cy="0" r="20" fill="{BRANCO}" stroke="{NOITE}" stroke-width="2.6"/>'
        pl += PC.telefone(-ww / 2 + 38, 0, 1.0, VERMELHO)
        pl += text(-ww / 2 + 70, fs * 0.36, 'Liga 192', fs, 800, BRANCO, 'start', -0.03)
        pulse = 1 + 0.04 * max(0, math.sin((v - M['liga']) * 6)) if v > M['liga'] + 0.4 else 1
        s += grp(pl, 180, Y192, pD * pulse)
    # sirene: ondas em volta do 192
    if v > M['liga'] + 0.2:
        for i in range(2):
            q = ((v - M['liga']) * 0.9 + i * 0.5) % 1
            hw = (tw('Liga 192', 30, 800, -0.03) + 92) / 2 + 6
            s += f'<rect x="{180 - hw - 30 * q:.2f}" y="{Y192 - 41 - 12 * q:.2f}" width="{2 * hw + 60 * q:.2f}" height="{82 + 24 * q:.2f}" rx="{41 + 12 * q:.2f}" fill="none" stroke="{VERMELHO}" stroke-width="3" opacity="{0.7 * (1 - q):.3f}"/>'
    return s


# ------------------------------------------------------------------ s8: eu agora corro do sol
FOGE8 = dict(k=1, T=0.5, Lland=30, Lpush=44, lift=38, heel=8, vel=330)
PAS8 = Bs.Passada(60.0, 68.0, lambda v: FOGE8)


def cena8(t, v):
    s = ''
    cx, cy, r = 186, 410, 118
    pd = entra(v, CN['s8'][1] + 0.05, 0.5)
    disco = f'<circle cx="{cx + 5}" cy="{cy + 6}" r="{r}" fill="{NOITE}"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="{AMA}" stroke="{NOITE}" stroke-width="3.2"/>'
    s += grp(disco, 0, 0, pd, ox=cx, oy=cy)
    gy, sc = 492, 0.46
    s += Bs.chao_corre(cx - 86, cx + 86, gy, PAS8.dist(v) * sc, pd, NOITE, 26)
    s += Bs.corredor(PAS8, v, cx + 10, gy, sc, gordo=True, cara='cansado', suor=1.0)
    s += gotas_cabeca(cx + 10, gy - 0.46 * 236, sc, v, 1.0)
    # o sol bravo vem atrás
    bob = 4 * math.sin(v * 5)
    psol = E(seg(v, M['eu_agora'] - 0.3, 0.6))
    s += grp(PC.sol(0, 0, 30, v, 'bravo', 11, 40), 54 + 10 * psol, 318 + bob, entra(v, CN['s8'][1] + 0.3, 0.45))
    s += balao(v, M['lampiao_s'] - 0.12, M['son4_fim'] + 0.3, 26, TOP - 2, 308, 62, (204, 340),
               [['Lampião', 'correu', 'de', 'Mossoró.'], ['Eu', 'agora', '*corro', '*do', '*sol.*']], 15,
               [M['lampiao_s'], M['eu_agora']])
    return s


# ------------------------------------------------------------------ fecho: tela 'Quais 3 dias' do app + CTA
SEL = [(1, 0.0), (3, 0.3), (5, 0.6)]
DIAS_APP = ['Dom', 'Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb']
T_SEMANA = M['tres'] + 0.1
T_LUGAR = M['joelho_n']


def tela_dias(sx, sy, sw_, sh_, v, t):
    M_ = 14
    s = f'<rect x="{sx}" y="{sy}" width="{sw_}" height="{sh_}" fill="{CREME}"/>'
    n, g = 7, 3
    segw = (sw_ - 2 * M_ - (n - 1) * g) / n
    for i in range(n):
        s += f'<rect x="{sx + M_ + i * (segw + g):.2f}" y="{sy + 16}" width="{segw:.2f}" height="4" rx="2" fill="{LARANJA if i < 5 else "#D3D9EE"}"/>'
    s += text(sx + M_, sy + 42, 'Quais 3 dias você', 13.5, 800, AZUL, 'start', -0.03)
    s += text(sx + M_, sy + 58, 'vai correr?', 13.5, 800, AZUL, 'start', -0.03)
    s += text(sx + M_, sy + 76, 'Deixe um dia de descanso', 8.2, 600, '#34479A', 'start', -0.01)
    s += text(sx + M_, sy + 87, 'entre as corridas.', 8.2, 600, '#34479A', 'start', -0.01)
    bw = (sw_ - 2 * M_ - 6 * 3) / 7
    for i, d in enumerate(DIAS_APP):
        on = any(i == j and v >= T_SEMANA + dt for j, dt in SEL)
        pk = 0
        for j, dt in SEL:
            if i == j: pk = seg(v, T_SEMANA + dt, 0.25)
        x = sx + M_ + i * (bw + 3)
        sc_ = 1 + 0.12 * math.sin(math.pi * pk) if 0 < pk < 1 else 1
        s += grp(C.app_dia(0, 0, bw, d, on), x, sy + 98, sc_, ox=x + bw / 2, oy=sy + 98 + bw * 0.59)
    pc = seg(v, T_LUGAR - 0.15, 0.4)
    if pc > 0:
        cy0 = sy + 140
        c = rrect(sx + M_, cy0, sw_ - 2 * M_, 64, 12, BRANCO, AZUL, 2, (3, 3))
        linhas = [('Corrida:', 'segunda, quarta, sexta'), ('Fortalecimento:', 'terça e quinta'), ('Descanso:', 'os outros dias')]
        for j, (a, b_) in enumerate(linhas):
            yy = cy0 + 18 + j * 16
            aw = tw(a, 8.4, 800, -0.01)
            c += text(sx + M_ + 10, yy, a, 8.4, 800, AZUL, 'start', -0.01)
            c += text(sx + M_ + 14 + aw, yy, b_, 8.4, 600, '#34479A', 'start', -0.01)
        s += grp(c, 0, 10 * (1 - E(pc)), op=cl(pc * 1.8))
    return s


def celular(cx, cy, sc, t, v):
    if sc <= 0.001: return ''
    W_, H_ = 222, 236
    x0, y0 = -W_ / 2, -H_ / 2
    BZ = 4.5
    s = rrect(x0, y0, W_, H_, 28, '#10183A', NOITE, 2, (5, 6))
    sx, sy, sw_, sh_ = x0 + BZ, y0 + BZ, W_ - 2 * BZ, H_ - 2 * BZ
    s += f'<clipPath id="cel"><rect x="{sx}" y="{sy}" width="{sw_}" height="{sh_}" rx="24"/></clipPath>'
    s += f'<g clip-path="url(#cel)">{tela_dias(sx, sy, sw_, sh_, v, t)}</g>'
    return grp(s, cx, cy, sc)


LOGO_TOP, CEL_Y, CEL_SC, BTN_Y = 94, 362, 1.06, 522
T_BTN = M['link'] - 0.15
T_LAMP = M['nar_fim'] + 0.1


def botao(v, t0):
    fs, hh = 14, 34
    lw = tw('Começar hoje', fs, 800, -0.02)
    aw = 12
    bw_ = lw + 8 + aw + 40
    bt = rrect(-bw_ / 2, -hh / 2, bw_, hh, hh / 2, LARANJA_V, NOITE, 2.5, (3, 4))
    x0 = -bw_ / 2 + 20
    bt += text(x0, fs * 0.36, 'Começar hoje', fs, 800, NOITE, 'start', -0.02)
    ax_ = x0 + lw + 8
    bt += (f'<path d="M {ax_:.2f} 0 L {ax_ + aw:.2f} 0 M {ax_ + aw - 4.5:.2f} -4.5 L {ax_ + aw:.2f} 0 L {ax_ + aw - 4.5:.2f} 4.5" '
           f'fill="none" stroke="{NOITE}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>')
    pb = seg(v, t0, 0.5)
    pulse = 1 + 0.035 * max(0, math.sin((v - t0 - 0.6) * 4.2)) if v > t0 + 0.6 else 1
    return grp(bt, 180, BTN_Y, B(pb) * pulse)


def fecho(t, v):
    s = logo(180, LOGO_TOP, 34, LARANJA, NOITE, t=v, t0=FECHO + 0.05)
    pcel = seg(v, M['nocsd'] + 0.5, 0.5)
    s += celular(180, CEL_Y, CEL_SC * B(pcel), t, v)
    s += botao(v, T_BTN)
    # Lampião no canto, só tirando o chapéu
    pl = E(seg(v, T_LAMP, 0.4))
    if pl > 0:
        s += grp(L.tira_chapeu(seg(v, T_LAMP + 0.35, 0.6)), 300, 640 + 4 - 34 * pl + 40 * (1 - pl), 0.3)
    return s


FUN = {'s1': cena1, 's2': cena2, 's3': cena3, 's3b': cena3b, 's4': cena4, 's5': cena5, 's6': cena6,
       's7': cena7, 's8': cena8, 'fecho': fecho}


def mini(kind, op=1.0, dy=0.0):
    if op <= 0: return ''
    cb, ca = (AMARELO_C, CREME) if kind == 'L' else (LARANJA, NOITE)
    return f'<g opacity="{op:.3f}">{logo(180, MINI_TOP + dy, 23, cb, ca, sw=2)}</g>'


def mini_state(v):
    pin = seg(v, CENAS[1][1] - 0.1, 0.45)
    pout = seg(v, FECHO - 0.35, 0.35)
    return cl(pin * 1.5) * (1 - pout), (1 - E(pin)) * -14 - 14 * E(pout)


def frame(t):
    v = k(t)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="1080" height="1920">']
    cur = 0
    for i, c in enumerate(CENAS):
        if v >= c[1] - 0.15: cur = i
    kind = CENAS[cur][3]
    prev = CENAS[cur - 1][3] if cur > 0 else kind
    mop, mdy = mini_state(v)
    out.append(bg(prev))
    out.append(mini(prev, mop, mdy + DY))
    if prev != kind:
        p = E(seg(v, CENAS[cur][1] - 0.15, 0.6))
        out.append(f'<clipPath id="wp"><circle cx="{Bs.WIPE_C[0]}" cy="{Bs.WIPE_C[1]}" r="{430 * p:.2f}"/></clipPath>')
        out.append(f'<g clip-path="url(#wp)">{bg(kind)}{mini(kind, mop, mdy + DY)}</g>')
    for nome, a, b, _ in CENAS:
        if v < a - 0.3 or v > b + 0.35: continue
        if nome == 'fecho':
            out.append(FUN[nome](t, v))
        elif nome == 's1':
            out.append(grp(FUN[nome](t, v), Bs.whip(v, -5, b), 0))
        else:
            dx = Bs.whip(v, a, b)
            if abs(dx) > 400: continue
            out.append(grp(FUN[nome](t, v), dx, DY))
    out.append('</svg>')
    return ''.join(out)
