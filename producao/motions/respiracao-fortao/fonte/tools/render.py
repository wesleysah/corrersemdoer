"""Motion 'Respiração com o Fortão' (Correr Sem Doer). Roxo e céu intercalados, chapados.
O Fortão (sabe) ensina; o Sonhador (não sabe) faz tudo errado. Desenhos do fluxo do ar no estilo do roteiro 8.
Cada quadro é função pura do tempo t. Tempos em v = tempo do vídeo sem o OFF (linha do tempo em tl.py)."""
import sys, math, json
sys.path.insert(0, '/home/user/resp/tools')
from lib import *
import base as Bs
import fortao as F
import pecas as P
import desenho as D
from tl import w, we, FIM

Bs.FONES = True
Bs.ETIQUETA = True
Bs.CTA2 = 42.75
Bs.TOQUE = 45.85

OFF = 0.25
DUR = OFF + FIM + 1.6
ENV = json.load(open('/home/user/resp/aud/tl.json'))['env']

ROXO, CEU = '#6B45D1', '#FF8FA3'  # CEU agora é o rosa do app (pedido dele: feed já está azul demais)
ROXO_ESC = '#4F2FC0'
COR = {'P': (CREME, AMARELO_C), 'C': (NOITE, ROXO_ESC)}
CENAS = [('s1', -1.0, 3.55, 'P'), ('s2', 3.55, 16.62, 'C'), ('s3', 16.62, 26.21, 'P'),
         ('s4', 26.21, 33.1, 'C'), ('s5', 33.1, 42.25, 'P'), ('fecho', 42.25, 999, 'C')]
FECHO = CENAS[-1][1]
MINI_TOP = 110
DY = 8


def k(t):
    return t - OFF


def fala(q, v):
    e = ENV[q]
    i = int((v + OFF) * 30)
    if i < 0 or i >= len(e): return 0.0
    return cl((e[i] - 0.12) / 0.6)


def bg(kind):
    return f'<rect x="-10" y="-10" width="{W + 20}" height="{H + 20}" fill="{ROXO if kind == "P" else CEU}"/>'


# ------------------------------------------------------------------ texto
def fit(lines, size, maxw=292):
    sp = lambda sz: tw(' ', sz, 800) - 0.045 * sz
    wmax = max(sum(tw(t, size, 800, -0.045) for t, _ in ln) + sp(size) * (len(ln) - 1) for ln in lines)
    return min(size, size * maxw / wmax), wmax


def tit(v, t0, t1, lines, kind, size=27, top=196, times=None):
    """título de 1 ou 2 linhas. lines: lista de linhas, cada uma lista de palavras; palavra com * = cor de destaque.
    times: lista com o tempo de entrada de cada linha (senão entra palavra a palavra a partir de t0)."""
    if v < t0 - 0.05 or v > t1 + 0.05: return ''
    c, ac = COR[kind]
    L = [[(w_.strip('*'), ac if w_.startswith('*') else c) for w_ in ln] for ln in lines]
    sz, _ = fit(L, size)
    out = ''
    for li, ln in enumerate(L):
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


def ft(fx, fy, sc, pt):
    """ponto do sistema do Fortão para a tela."""
    return fx + pt[0] * sc, fy + pt[1] * sc


def brilho(x, y, r):
    """estrelinha de 4 pontas (brilho no sorriso)."""
    if r <= 0.2: return ''
    q = r * 0.28
    d = f'M {x} {y - r} Q {x + q} {y - q} {x + r} {y} Q {x + q} {y + q} {x} {y + r} Q {x - q} {y + q} {x - r} {y} Q {x - q} {y - q} {x} {y - r} Z'
    return f'<path d="{d}" fill="{BRANCO}" stroke="{NOITE}" stroke-width="1.6" stroke-linejoin="round"/>'


# ------------------------------------------------------------------ s1: "Para. Só pelo nariz?"
CORRE = dict(k=1, T=0.62, Lland=28, Lpush=40, lift=34, heel=8, vel=300)
PAS1 = Bs.Passada(-1.5, 4.5, lambda v: CORRE)


def cena1(t, v):
    c, ac = COR['P']
    s = ''
    # Sonhador correndo no fundo, boca fechada, bochecha cheia, nariz assobiando
    gy = 520
    s += Bs.chao_corre(26, 172, gy, PAS1.dist(v) * 0.44, 1.0, CREME, 26)
    s += Bs.corredor(PAS1, v, 96, gy, 0.44, gordo=True, cara='bochecha', suor=0.6)
    hx, hy = 96 + 4, gy - 0.44 * 232
    s += D.assobio(hx + 8, hy + 6, v, 1.0)
    # Fortão de frente, mão espalmada: "Para."
    pm = E(seg(v, -0.6, 0.55))
    fo = fala('fort', v)
    fort = D.fortao_para(fo, pm, v)
    s += grp(fort, 236, 520, 0.86)
    # brilho no sorriso
    pb = seg(v, w('Não') - 0.1, 0.7)
    if 0 < pb < 1:
        s += brilho(236 + 20 * 0.86, 520 - 226 * 0.86, 7 * math.sin(math.pi * pb))
    hx_, hy_ = 236 + 76 * 0.86, 520 - 236 * 0.86
    s += Bs.tag(hx_ + 4, hy_ - 30, 'Para.', seg(v, w('Para') - 0.1, 0.4), AMARELO_C, 16, NOITE)
    # título
    L = [['Correr', 'só'], ['pelo', '*nariz?']]
    s += tit(v, -0.25, 99, L, 'P', 36, 112, times=[-0.25, 0.05])
    sz, _ = fit([[(x, c) for x in ln] for ln in L], 36)
    lw = linha_larg(['pelo', 'nariz?'], sz)
    s += selo(180 + lw / 2 + 22, 112 + sz * 0.8 + sz * 1.12 - sz * 0.33, False, seg(v, w('nariz') - 0.05, 0.4), 15)
    return s


# ------------------------------------------------------------------ peito do Fortão (cenas 2 e 3)
PX, PY, PW, PH = 36, 262, 288, 250
FX, FY = 180, 578


def ar_fluxo(fx, fy, sc, v, nariz, boca, desce, sentido=1, vel=1.0, op=1.0, galhos=0.0):
    """faixas e bolinhas do ar: nariz (fina), boca (larga), descida pela traqueia e galhos nos pulmões."""
    def T(c): return tuple(ft(fx, fy, sc, p) for p in c)
    s = ''
    cn, cb, cd = T(D.C_NARIZ), T(D.C_BOCA), T(D.C_DESCE)
    s += D.faixa_ar(cn, nariz, 3.6 * sc, op)
    s += D.faixa_ar(cb, boca, 8.5 * sc, op)
    if nariz >= 1: s += D.bolinhas(cn, v, 0.55 * vel, 4, 2.3 * sc, op, sentido)
    if boca >= 1: s += D.bolinhas(cb, v, 0.7 * vel, 7, 3.2 * sc, op, sentido, fase=0.3)
    if desce > 0:
        s += D.bolinhas(cd, v, 0.9 * vel, 5, 3.0 * sc, op * cl(desce * 3), sentido, cor=NOITE, ate=E(desce))
    if galhos > 0:
        for cg in (T(D.C_PE), T(D.C_PD)):
            s += D.bolinhas(cg, v, 0.9 * vel, 3, 2.6 * sc, op * cl(galhos * 3), sentido, cor=NOITE, fase=0.15)
    return s


def tag_ft(fx, fy, sc, x, y, label, p, to, op=1.0, size=12):
    if p <= 0 or op <= 0: return ''
    return grp(D.tag_seta(x, y, label, p, ft(fx, fy, sc, to), BRANCO, size, AZUL, NOITE), op=op)


def cena2(t, v):
    s = ''
    T_ENTRA = 3.6
    pin = E(seg(v, T_ENTRA, 0.5))
    # estados
    p_nariz = seg(v, w('sozinho') - 0.2, 0.7)
    p_boca = seg(v, w('boca') - 0.1, 0.7)
    corte = seg(v, w('desce', 13) - 0.4, 0.5)
    p_desce = seg(v, w('desce', 13) + 0.1, 0.9)
    cheio = IO(seg(v, w('enche', 15) - 0.1, 1.1))
    galhos = seg(v, w('enche', 15) - 0.2, 0.5)
    glow = math.sin(math.pi * seg(v, w('pulmões') - 0.1, 1.0)) if v > w('pulmões') - 0.1 else 0
    fo = fala('fort', v)
    olhos = 'abertos'
    inner = D.busto(fo, 'fala', 0.0, cheio, 1.0, None, glow, 0.0, 0.0, 1.0, 'b2', olhos, corte)
    inner = grp(inner, FX, FY, 1.0)
    # pernas saindo do short (o corte é só a parte de cima)
    pern = ''.join(F.membro([(14 * d, -96), (15 * d, -16)], F.PELE, 27, 19) for d in (-1, 1))
    inner = grp(pern, FX, FY) + inner
    # nariz sozinho: bolinhas devagar e poucas; com a boca, mais ar
    vel = 1.0 if v < w('boca') else 1.5
    inner += ar_fluxo(FX, FY, 1.0, v, p_nariz, p_boca, p_desce, 1, vel, 1.0, galhos)
    # etiquetas
    out_tags = 1 - seg(v, 16.3, 0.3)
    inner += tag_ft(FX, FY, 1.0, 76, 320, 'nariz', seg(v, w('sozinho') + 0.1, 0.5), D.bez(*D.C_NARIZ, 0.2), out_tags)
    inner += tag_ft(FX, FY, 1.0, 286, 330, 'boca', seg(v, w('boca') + 0.15, 0.5), D.bez(*D.C_BOCA, 0.2), out_tags)
    inner += tag_ft(FX, FY, 1.0, 84, 410, 'traqueia', seg(v, w('traqueia') - 0.1, 0.5), (0, -190), out_tags)
    inner += tag_ft(FX, FY, 1.0, 276, 470, 'pulmões', seg(v, w('pulmões') - 0.1, 0.5), (22, -168), out_tags)
    # X no "só o nariz" e certo no "nariz + boca"
    inner += selo(116, 320, False, seg(v, w('conta') - 0.05, 0.4) * (1 - seg(v, w('boca') - 0.1, 0.25)), 12)
    # Sonhador aliviado: "Aaah... finalmente."
    ps = seg(v, w('Aaah', q='sonh') - 0.35, 0.4) * (1 - seg(v, we('finalmente') + 0.05, 0.35))
    if ps > 0:
        son = P.parado(v, 'alivio', True, 0.0, 0.0, 0.4, outra='solta')
        fora = grp(son, SX - 70 * (1 - E(ps)), SY, 0.34)
        bt = text(0, 4.4, 'Aaah... finalmente.', 12.5, 800, AZUL, 'middle', -0.02)
        fora += balao_lado(BX, BY, BW, BH, BT, bt, B(seg(v, w('Aaah', q='sonh') - 0.1, 0.35)) * (1 - seg(v, we('finalmente') + 0.05, 0.3)))
    else:
        fora = ''
    s += grp(cartao(PX, PY, PW, PH, inner, 'pn2'), 0, 24 * (1 - pin), lerp(0.92, 1, pin), ox=180, oy=PY + PH / 2)
    s += fora
    # títulos
    s += tit(v, w('Correndo') - 0.1, w('Quando') - 0.15, [['Correndo,', 'o', 'corpo'], ['pede', '*muito', '*ar.']], 'C')
    s += tit(v, w('Quando') - 0.05, w('Nariz', 9) - 0.15, [['Ritmo', 'subiu?'], ['Só', 'o', 'nariz', '*não', '*dá.']], 'C',
             times=[w('Quando') - 0.05, w('sozinho') - 0.1])
    s += tit(v, w('Nariz', 9) - 0.05, w('desce', 13) - 0.45, [['*Nariz', '+', '*boca:'], ['tá', 'liberado.']], 'C',
             times=[w('Nariz', 9) - 0.05, w('liberado') - 0.15])
    sz = fit([[('tá', 0), ('liberado.', 0)]], 27)[0]
    lw = linha_larg(['tá', 'liberado.'], sz)
    pv = seg(v, w('liberado') + 0.05, 0.4) * (1 - seg(v, w('desce', 13) - 0.45, 0.25))
    s += selo(180 + lw / 2 + 20, 196 + sz * 0.8 + sz * 1.12 - sz * 0.33, True, pv, 13)
    s += tit(v, w('desce', 13) - 0.45, 99, [['O', 'ar', 'desce'], ['e', 'enche', 'os', '*pulmões.']], 'C',
             times=[w('desce', 13) - 0.45, w('enche', 15) - 0.2])
    return s


# Sonhador fora do quadro, no canto de baixo, com o balão no rodapé (pedido dele: nada em cima do Fortão)
SX, SY = 60, 552
BX, BY, BW, BH, BT = 106, 528, 152, 32, (86, 510)


def balao_lado(x, y, w_, h_, tail, inner, sc):
    """balão com rabinho saindo do lado esquerdo até tail."""
    if sc <= 0.001: return ''
    tx, ty = tail
    my = y + h_ / 2
    r = min(h_ / 2, 20)
    tri = f'M {x + 2:.2f} {my - 8:.2f} L {tx:.2f} {ty:.2f} L {x + 2:.2f} {my + 6:.2f}'
    o = f'<path d="{tri} Z" fill="{NOITE}" transform="translate(4 5)"/>'
    o += f'<rect x="{x + 4:.2f}" y="{y + 5:.2f}" width="{w_}" height="{h_}" rx="{r:.2f}" fill="{NOITE}"/>'
    o += f'<rect x="{x:.2f}" y="{y:.2f}" width="{w_}" height="{h_}" rx="{r:.2f}" fill="{BRANCO}" stroke="{NOITE}" stroke-width="3"/>'
    o += f'<path d="{tri}" fill="{BRANCO}" stroke="{NOITE}" stroke-width="3" stroke-linejoin="round"/>'
    o += f'<rect x="{x - 0.5:.2f}" y="{my - 7:.2f}" width="4" height="12" fill="{BRANCO}"/>'
    o += f'<g transform="translate({x + w_ / 2:.2f} {my:.2f})">{inner}</g>'
    return grp(o, 0, 0, sc, ox=tx, oy=ty)



def balao_fala_c(x, y, w_, h_, tail, inner, sc):
    if sc <= 0.001: return ''
    inner = f'<g transform="translate({x + w_ / 2:.2f} {y + h_ / 2:.2f})">{inner}</g>'
    return Bs.balao_fala(x, y, w_, h_, tail, inner, sc)


# ------------------------------------------------------------------ s3: diafragma e barriga
def resp_loop(v, per=2.2, off=0.0):
    """0..1 respiração calma em ciclo (puxa mais rápido, solta mais devagar)."""
    q = ((v - off) / per) % 1
    return IO(q / 0.45) if q < 0.45 else 1 - IO((q - 0.45) / 0.55)


def cena3(t, v):
    s = ''
    T_PUXA, T_SOLTA = w('Puxou'), w('Soltou')
    p_diaf = seg(v, w('diafragma') - 0.45, 0.4)
    insp = IO(seg(v, w('desce', 21) - 0.25, 1.4))
    expi = IO(seg(v, w('ela', 23) - 0.2, 1.2))
    a = insp * (1 - expi)                      # 0 relaxado, 1 cheio
    pm = E(seg(v, w('Mão') - 0.1, 0.5))
    # divisão lado a lado (barriga x ombro)
    T_SPLIT = w('ombro') - 0.25
    sp = IO(seg(v, T_SPLIT, 0.55))
    if sp > 0:
        a = lerp(a, resp_loop(v, 2.0, T_SPLIT + 0.2), cl(sp * 1.5))
    pw = lerp(PW, 138, sp)
    fsc = lerp(1.0, 0.62, sp)
    fx = lerp(FX, PX + 69, sp)
    fy = lerp(FY, 471, sp)
    fo = fala('fort', v)
    ins = a
    inner = ''.join(F.membro([(14 * d, -96), (15 * d, -16)], F.PELE, 27, 19) for d in (-1, 1))
    inner += D.busto(fo, 'fala', ins, lerp(0.3, 1.0, ins), 1.0, ins if p_diaf > 0 else None, 0.0,
                     0.45 * math.sin(math.pi * seg(v, w('diafragma') - 0.1, 0.9)) if v > w('diafragma') - 0.1 else 0.0,
                     pm, 1.0, 'b3', 'abertos', 1.0)
    inner = grp(inner, fx, fy, fsc)
    # ar entrando na puxada, saindo na soltada
    fl = 1 - seg(v, T_SPLIT - 0.1, 0.3)
    if v < w('ela', 23) - 0.2:
        pa = math.sin(math.pi * seg(v, w('desce', 21) - 0.35, 1.6))
        inner += ar_fluxo(fx, fy, fsc, v, 1.0, 1.0, 1.0, 1, 1.4, pa * fl, 1.0)
    else:
        pa = math.sin(math.pi * seg(v, w('ela', 23) - 0.3, 1.4))
        # soltando: só pela boca, de dentro para fora
        def Tt(c): return tuple(ft(fx, fy, fsc, p) for p in c)
        inner += D.faixa_ar(Tt(D.C_BOCA), 1.0, 8.5 * fsc, pa * fl)
        inner += D.bolinhas(Tt(D.C_BOCA), v, 0.9, 7, 3.2 * fsc, pa * fl, -1, fase=0.3)
        inner += D.bolinhas(Tt(D.C_DESCE), v, 0.9, 5, 3.0 * fsc, pa * fl, -1, cor=NOITE)
    # setinhas da barriga e etiqueta do diafragma
    out_t = 1 - seg(v, T_SPLIT - 0.2, 0.3)
    inner += tag_ft(fx, fy, fsc, 84, 486, 'diafragma', seg(v, w('diafragma') - 0.1, 0.5), (-26, -140), out_t)
    pbar = seg(v, w('barriga', 21) - 0.2, 0.4) * out_t
    if pbar > 0:
        for d in (-1, 1):
            x0 = fx + d * (44 + 8 * ins) * fsc
            y0 = fy - 132 * fsc
            ar_ = (f'<path d="M {x0:.2f} {y0:.2f} l {d * 14:.2f} 0 m {-d * 5:.2f} -5 l {d * 5:.2f} 5 l {-d * 5:.2f} 5" '
                   f'stroke="{LARANJA}" stroke-width="3.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
            inner += f'<g opacity="{pbar * (0.35 + 0.65 * ins):.3f}">{ar_}</g>'
    # rótulo da cena dividida (lado do Fortão)
    if sp > 0:
        inner += selo(PX + pw - 20, PY + 20, True, seg(v, T_SPLIT + 0.35, 0.4), 12)
        pl, _ = pill(0, 0, 'barriga enche', 11.5, AMARELO_C, NOITE, 800, 2.4, (3, 4))
        inner += grp(pl, PX + pw / 2, PY + PH - 22, B(seg(v, T_SPLIT + 0.45, 0.4)))
    s += cartao(PX, PY, pw, PH, inner, 'pn3')
    # cartão do Sonhador: ombro sobe, ar só em cima
    if sp > 0:
        rx = lerp(372, 186, sp)
        lift = resp_loop(v, 1.3, T_SPLIT)
        son = P.parado(v, 'ofegante', True, 0.0, 0.0, 0.0, outra='solta')
        g = f'<g transform="translate({rx + 66:.2f} 494) scale(0.4) translate(0 {-12 * lift:.2f}) scale(1 {1 + 0.03 * lift:.4f})">{son}</g>'
        # setas vermelhas nos ombros
        for d in (-1, 1):
            ax = rx + 66 + d * 26
            ay = 494 - 0.4 * 196 - 10 - 8 * lift
            g += (f'<path d="M {ax:.2f} {ay + 12:.2f} L {ax:.2f} {ay:.2f} M {ax - 5:.2f} {ay + 5:.2f} L {ax:.2f} {ay:.2f} L {ax + 5:.2f} {ay + 5:.2f}" '
                  f'stroke="{VERMELHO}" stroke-width="3.4" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="{0.4 + 0.6 * lift:.3f}"/>')
        g += D.pulmaozinho(rx + 66, 318, 0.62, lift, 'son3', nivel=0.33)
        g += selo(rx + 118, PY + 20, False, seg(v, T_SPLIT + 0.5, 0.4), 12)
        pl, _ = pill(0, 0, 'ombro sobe', 11.5, BRANCO, VERMELHO, 800, 2.4, (3, 4))
        g += grp(pl, rx + 69, PY + PH - 22, B(seg(v, T_SPLIT + 0.6, 0.4)))
        s += cartao(rx, PY, 138, PH, g, 'pn3b', '#FFE3D6')
    # títulos
    s += tit(v, w('segredo') - 0.35, w('Mão') - 0.15, [['O', '*segredo:'], ['pra', 'onde', 'o', 'ar', 'vai.']], 'P',
             times=[w('segredo') - 0.35, w('vai', 17) - 0.5])
    s += tit(v, w('Mão') - 0.1, T_PUXA - 0.15, [['*Mão', '*na', '*barriga.']], 'P', top=210)
    s += tit(v, T_PUXA - 0.05, T_SOLTA - 0.15, [['*Puxou:'], ['barriga', 'enche.']], 'P',
             times=[T_PUXA - 0.05, w('barriga', 21) - 0.15])
    s += tit(v, T_SOLTA - 0.05, T_SPLIT - 0.1, [['*Soltou:'], ['barriga', 'desce.']], 'P',
             times=[T_SOLTA - 0.05, w('ela', 23) - 0.1])
    s += tit(v, T_SPLIT, 99, [['E', 'o', '*ombro?'], ['Fica', 'quietinho.']], 'P',
             times=[T_SPLIT, w('quietinho') - 0.15])
    return s


# ------------------------------------------------------------------ s4: 3 passos puxa, 2 solta
PASSOS = None


def _params4(v):
    d = dict(CORRE)
    d['T'] = 1.44 if PASSOS[2] <= v < PASSOS[3] else 1.12
    d['vel'] = 150
    d['Lland'], d['Lpush'], d['lift'] = 24, 34, 26
    return d


def cena4(t, v):
    s = ''
    c, ac = COR['C']
    gy = 452
    sc = 0.64
    s += Bs.chao_corre(34, 326, gy, PAS4.dist(v) * sc, 1.0, NOITE, 30)
    s += F.corredor(PAS4, v, 116, gy, sc)
    # pulmãozinho: enche em 3, esvazia em 2
    n = sum(1 for x in PASSOS if v >= x)
    if n <= 3:
        alvo = n / 3
        p0 = PASSOS[n - 1] if n > 0 else 0
        cheio = lerp((n - 1) / 3 if n > 0 else 0, alvo, E(seg(v, p0, 0.4))) if n > 0 else 0
    else:
        p0 = PASSOS[n - 1]
        cheio = lerp(1 - (n - 4) / 2, 1 - (n - 3) / 2, E(seg(v, p0, 0.4)))
    if v > PASSOS[-1] + 0.56:     # depois da contagem, segue no ritmo 3 e 2
        cheio = 0.0
    pl = E(seg(v, 26.5, 0.5))
    s += grp(D.pulmaozinho(0, 0, 0.62, cheio, 'p4', bolha=True), 268, 322, B(pl) if pl < 1 else 1)
    fase = 'puxa' if n <= 3 else 'solta'
    if 0 < n <= 5 and v < PASSOS[-1] + 0.5:
        lab = 'puxa' if fase == 'puxa' else 'solta'
        plb, _ = pill(0, 0, lab, 12.5, AMARELO_C if fase == 'puxa' else LARANJA_V, NOITE, 800, 2.4, (3, 4))
        s += grp(plb, 268, 360, 1.0)
    # pegadas com números
    xs = [72, 126, 180, 234, 288]
    for i, x in enumerate(xs):
        ac_on = v >= PASSOS[i]
        pp = seg(v, PASSOS[i], 0.35)
        cor = (AMARELO_C if i < 3 else LARANJA_V) if ac_on else CREME
        op = 1.0 if ac_on else 0.8
        yy = 490 + (5 if i % 2 == 0 else -5)
        s += D.pegada(x + (-7 if i % 2 == 0 else 7), yy, 1.0 * (1 + 0.18 * math.sin(math.pi * pp)), -8 if i % 2 == 0 else 8, cor, op)
        num = str(i + 1 if i < 3 else i - 2)
        s += text(x, 532, num, 17, 800, NOITE if ac_on else 'rgba(20,41,111,0.45)', 'middle', -0.02)
    # chaves "puxa" e "solta" embaixo dos números
    s += tit(v, w('Agora') - 0.1, w('puxa', 27) - 0.25, [['No', '*ritmo'], ['dos', 'passos.']], 'C')
    s += tit(v, w('puxa', 27) - 0.15, 99, [['*Puxa', 'em', '3,'], ['solta', 'em', '2.']], 'C',
             times=[w('puxa', 27) - 0.15, w('solta', 28) - 0.15])
    return s


# ------------------------------------------------------------------ s5: o ar acaba? é a velocidade
def _params5(v):
    d = dict(CORRE)
    q = IO(seg(v, T_DIM, 1.0))
    d['T'] = lerp(0.5, 0.8, q)
    d['vel'] = lerp(360, 190, q)
    d['lift'] = lerp(36, 24, q)
    return d


def cena5(t, v):
    s = ''
    gy = 500
    sc = 0.55
    q = IO(seg(v, T_DIM, 1.0))
    s += Bs.chao_corre(28, 214, gy, PAS5.dist(v) * sc, 1.0, CREME, 26)
    cara = 'ofegante' if v < T_DIM + 0.4 else 'feliz'
    s += Bs.corredor(PAS5, v, 112, gy, sc, gordo=True, cara=cara, suor=1 - q)
    # balão "Eu... tô... ótimo."
    ta, tb, tc = w('Eu', q='sonh'), w('tô', q='sonh'), w('ótimo', q='sonh')
    pb = seg(v, ta - 0.15, 0.3) * (1 - seg(v, we('ótimo') + 0.25, 0.3))
    if pb > 0:
        bt = ''
        ws = [('Eu...', ta), ('tô...', tb), ('ótimo.', tc)]
        x = -58
        for word, a in ws:
            pw_ = seg(v, a - 0.05, 0.25)
            if pw_ > 0:
                bt += text(x, 5 + 6 * (1 - E(pw_)), word, 14, 800, AZUL, 'start', -0.02, op=cl(pw_ * 1.6))
            x += tw(word + ' ', 14, 800, -0.02)
        s += balao_fala_c(36, 268, 150, 34, (108, 316), bt, B(seg(v, ta - 0.15, 0.3)) * (1 - seg(v, we('ótimo') + 0.25, 0.3)))
    # velocímetro e pulmão
    pv = E(seg(v, w('velocidade') - 0.35, 0.45))
    val = lerp(0.84 + 0.04 * math.sin(v * 9), 0.3, q)
    if pv > 0:
        s += grp(D.velocimetro(0, 0, 46, val), 268, 322, B(pv))
        lb, _ = pill(0, 0, 'velocidade', 11.5, BRANCO, AZUL, 800, 2.4, (3, 4))
        s += grp(lb, 268, 348, B(seg(v, w('velocidade') - 0.1, 0.4)))
    pl = E(seg(v, CENAS[4][1] + 0.1, 0.45))
    cheio = lerp(0.5 + 0.5 * math.sin(v * 2 * math.pi / 0.5), resp_loop(v, 2.0, T_DIM), q)
    s += grp(D.pulmaozinho(0, 0, 0.56, cheio, 'p5', bolha=True), 268, 434, B(pl) if pl < 1 else 1)
    # títulos
    s += tit(v, w('E', 33) - 0.1, w('Não', 34.9) - 0.15, [['E', 'se', 'o', 'ar'], ['*acabar', '*assim?']], 'P')
    s += tit(v, w('Não', 34.9) - 0.1, w('Se', 39.9) - 0.15, [['Não', 'é', 'o', 'nariz.'], ['É', 'a', '*velocidade.']], 'P',
             times=[w('Não', 34.9) - 0.1, w('velocidade') - 0.2])
    s += tit(v, w('Se', 39.9) - 0.1, 99, [['Não', 'sai', 'a', 'frase?'], ['*Diminui.']], 'P',
             times=[w('Se', 39.9) - 0.1, w('diminui') - 0.15])
    return s


# ------------------------------------------------------------------ fecho
LOGO_TOP, CEL_Y, CEL_SC, BTN_Y = 94, 362, 1.06, 522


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
    s = logo(180, LOGO_TOP, 34, ROXO_ESC, NOITE, t=v, t0=FECHO + 0.05)
    pcel = seg(v, Bs.CTA2 - 0.15, 0.5)
    s += Bs.celular(180, CEL_Y, CEL_SC * B(pcel), t, v)
    s += botao(v, w('Começa', 46) - 0.2)
    return s


FUN = {'s1': cena1, 's2': cena2, 's3': cena3, 's4': cena4, 's5': cena5, 'fecho': fecho}


def mini(kind, op=1.0, dy=0.0):
    if op <= 0: return ''
    cb, ca = (AMARELO_C, CREME) if kind == 'P' else (ROXO_ESC, NOITE)
    return f'<g opacity="{op:.3f}">{logo(180, MINI_TOP + dy, 23, cb, ca, sw=2)}</g>'


def mini_state(v):
    pin = seg(v, CENAS[1][1] - 0.1, 0.45)
    pout = seg(v, FECHO - 0.35, 0.35)
    return cl(pin * 1.5) * (1 - pout), (1 - E(pin)) * -14 - 14 * E(pout)


def _init():
    global PASSOS, PAS4, PAS5, T_DIM
    PASSOS = [w('Um', 29.8), w('dois', 30.3), w('três', 30.9), w('Um', 31.5), w('dois', 32.2)]
    T_DIM = w('diminui')
    PAS4 = Bs.Passada(PASSOS[0] - 8 * 0.56, 34.0, _params4)
    PAS5 = Bs.Passada(32.5, 43.0, _params5)


_init()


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
