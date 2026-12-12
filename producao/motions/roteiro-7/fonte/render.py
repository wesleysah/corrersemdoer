"""Motion 'Dia seguinte ao treino: normal ou alerta?' (Correr Sem Doer, roteiro 7). Paleta céu e laranja.
Cheinho laranja (o que não sabe) nas cenas de céu; sabichão amarelo (o que sabe) nas de laranja.
Cada quadro é função pura do tempo t. Tempos em v = tempo do arquivo da narração."""
import sys, math, json
sys.path.insert(0, '/home/user/r7/tools')
from lib import *
import base as Bs
from base import tag, whip, balao_fala, WIPE_C, _membro, AZ
import pecas as P
import canela as C
Bs.FONES = True
Bs.ETIQUETA = True

DY = 12
OFF = 0.25
MK = json.load(open('/home/user/r7/aud/marcas.json'))
WD = MK['words']
VOZ_DUR = 50.76
DUR = OFF + VOZ_DUR + 1.9


def w(txt, after=0.0):
    """início da primeira palavra 'txt' depois de 'after'."""
    for p in WD:
        if p[1] >= after and p[0].strip('.,:!?').lower() == txt.lower():
            return p[1]
    raise KeyError(txt)


T = dict(
    dia=w('Dia'), treino=w('treino'), descer=w('Descer'), esporte=w('esporte'), radical=w('radical'), calma=w('Calma'),
    dolorido=w('dolorido'), nem=w('nem'), problema=w('problema'),
    incomodo=w('incômodo'), um=w('um', 11), dois=w('dois', 11), pega=w('pega'), espalhado=w('espalhado'), melhora=w('melhora', 15),
    igual=w('Igual'), abriu=w('abriu'), duas=w('duas'), vezes=w('vezes'), destravou=w('destravou'),
    sinal=w('sinal', 20), alerta=w('alerta'), ponto=w('ponto'), geralmente=w('geralmente'), piora=w('piora', 24), naomelhora=w('não', 26),
    tres=w('Três'), parar=w('parar'), piora2=w('piora', 29), muda=w('muda'), naomelhora2=w('não', 33),
    nesses=w('Nesses'), descansa=w('descansa'), procura=w('procura'), avaliar=w('avaliar'),
    bancar=w('Bancar'), heroi=w('herói'), aumentar=w('aumentar'), tempo=w('tempo'), parado=w('parado'),
    ouvir=w('Ouvir'), tambem=w('também'), treino3=w('treino', 43),
    no=w('No', 44), correr=w('Correr', 44), descanso=w('descanso', 45), plano=w('plano'), afinal=w('Afinal'),
    descanso2=w('descanso', 48), corpo=w('corpo', 49), forte=w('forte'),
)

FECHO = T['ouvir'] - 0.17
CENAS = [('s1', -1.0, 9.15, 'A'), ('s2', 9.15, 20.35, 'L'), ('s3', 20.35, 28.0, 'A'),
         ('s4', 28.0, 35.25, 'L'), ('s5', 35.25, FECHO, 'A'), ('fecho', FECHO, 999, 'L')]
CEU_ESC = '#4E9FD3'      # degrau e chão nas cenas de céu
AREIA = '#F2E8D5'


def k(t):
    return t - OFF


def palavras(cx, base, ws, size, v, t0, step=0.12, ls=-0.045):
    return words_line(cx, base, ws, size, 800, ls, [seg(v, t0 + i * step, 0.3) for i in range(len(ws))])


def linha(x, y, label, ok, p, size=13):
    """pílula de lista: selo ✓/✕ + texto, alinhada à esquerda em x."""
    if p <= 0: return ''
    h = 34
    ww = tw(label, size, 800, -0.02) + 31 + 13
    s = rrect(x, y - h / 2, ww, h, h / 2, BRANCO, NOITE, 2.5, (3, 4))
    s += badge(x + 16, y, ok, 10, 2.2)
    s += text(x + 31, y + size * 0.36, label, size, 800, AZUL, 'start', -0.02)
    return grp(s, -14 * (1 - E(p)), 0, 1, op=cl(p * 2))


def titulo_badge(cx, base, label, size, color, ok, p):
    """palavra grande com selo ✓/✕ à direita, centralizados juntos."""
    if p <= 0: return ''
    lw = tw(label, size, 800, -0.045)
    r = size * 0.42
    tot = lw + 10 + 2 * r
    x0 = cx - tot / 2
    s = text(x0, base, label, size, 800, color, 'start', -0.045)
    s += grp(badge(x0 + lw + 10 + r, base - size * 0.34, ok, r, 3), 0, 0, B(seg(p, 0.35, 0.65)), ox=x0 + lw + 10 + r, oy=base - size * 0.34)
    return grp(s, 0, 12 * (1 - E(p)), op=cl(p * 1.6))


def cheinho2(v, x, gy, sc, cara, curva, mao, extra, pes, trem):
    g = P.parado(v, cara, True, curva, mao, 0.0, None, cara == 'feliz', 'solta', trem * 1.4, True, extra, pes)
    return f'<g transform="translate({x:.2f} {gy:.2f}) scale({sc:.4f})">{g}</g>'


def cheinho(v, x, gy, sc, cara='feliz', curva=0.0, outra='solta', mao=0.0, extra='', squash=1.0, atras=''):
    g = P.parado(v, cara, True, curva, mao, 0.0, None, cara == 'feliz', outra, 0.0, True, extra)
    return f'<g transform="translate({x:.2f} {gy:.2f}) scale({sc * (2 - squash):.4f} {sc * squash:.4f})">{atras}{g}</g>'


# ------------------------------------------------------------------ cena 1: descer a escada vira esporte radical
ST_X, ST_Y, ST_W, ST_H, ST_N = 40, 420, 54, 26, 3
CH1_SC = 0.54
# centro do corpo em cada degrau (o último é o chão depois da escada)
POS1 = [(ST_X + i * ST_W + ST_W * 0.5, ST_Y + i * ST_H) for i in range(ST_N)] + [(ST_X + ST_N * ST_W + ST_W * 0.62, ST_Y + ST_N * ST_H)]
# descida degrau por degrau: o pé da frente desce primeiro, o de trás vem depois (passo de quem está dolorido)
STEPS = [T['descer'] + 0.05, T['descer'] + 1.3, T['calma'] - 0.3]
STEP_A, STEP_B = 0.62, 0.5            # pé da frente descendo / pé de trás acompanhando
LANDS = [h + STEP_A for h in STEPS]   # pé da frente pousa (é aqui que dói)
LANDS2 = [h + STEP_A + STEP_B for h in STEPS]
PE_T, PE_F = (-16, -9), (14, -9)      # pés na pose parada (coordenadas do boneco)


def pos_cheinho(v):
    """corpo (x, y no chão), pés em coordenadas do boneco, tremor e quanto dói agora."""
    u = 1 / CH1_SC
    k = sum(1 for h in STEPS if v >= h) - 1
    if k < 0:
        x, y = POS1[0]
        return x, y, [PE_T, PE_F], 0.0, 0.0
    h = STEPS[k]
    (x0, y0), (x1, y1) = POS1[k], POS1[k + 1]
    pa = seg(v, h, STEP_A)
    pb = seg(v, h + STEP_A, STEP_B)
    # corpo: avança e desce junto com o pé da frente (joelho de trás dobrando), assenta no fim
    fa = IO(pa)
    bx = lerp(x0, lerp(x0, x1, 0.72), fa)
    by = lerp(y0, lerp(y0, y1, 0.96), IO(pa))
    if pb > 0:
        bx = lerp(bx, x1, IO(pb))
        by = lerp(by, y1, IO(pb))
    # leve afundada ao pousar (o músculo reclama)
    dip = 3.2 * math.sin(math.pi * seg(v, h + STEP_A - 0.02, 0.32))
    by += dip
    # pés no mundo
    ftx0, fty0 = x0 + PE_T[0] * CH1_SC, y0
    ffx0, ffy0 = x0 + PE_F[0] * CH1_SC, y0
    ftx1, ffx1 = x1 + PE_T[0] * CH1_SC, x1 + PE_F[0] * CH1_SC
    # pé da frente: sai do degrau, vai em frente e desce, com um arco curto e cuidadoso
    q = IO(seg(pa, 0.0, 0.9))
    fx = lerp(ffx0, ffx1, q)
    fy = lerp(ffy0, y1, IO(seg(pa, 0.08, 0.92))) - 4 * math.sin(math.pi * min(1, pa * 1.2))
    # pé de trás: só sai quando o da frente já pousou
    r = IO(pb)
    tx = lerp(ftx0, ftx1, r)
    ty = lerp(fty0, y1, IO(seg(pb, 0.1, 0.9))) - 4 * math.sin(math.pi * pb)
    pes = [((tx - bx) * u, (ty - by) * u - 9), ((fx - bx) * u, (fy - by) * u - 9)]
    trem = math.exp(-max(0.0, v - (h + STEP_A)) * 5) * (1 if v >= h + STEP_A else 0)
    return bx, by, pes, trem, pa


def capacete(p, v):
    """capacete vermelho caindo na cabeça do cheinho (coordenadas do boneco)."""
    if p <= 0: return ''
    dy = -120 * (1 - E(p)) + 6 * math.sin(math.pi * seg(p, 0.75, 0.25))
    s = (f'<path d="M -62 -246 Q -62 -310 0 -312 Q 62 -310 62 -246 Z" fill="{VERMELHO}" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>'
         f'<path d="M -8 -310 Q -6 -280 -4 -248" stroke="{BRANCO}" stroke-width="8" fill="none" stroke-linecap="round"/>'
         f'<path d="M -66 -246 L 78 -246" stroke="{AZ}" stroke-width="12" stroke-linecap="round"/>'
         f'<path d="M -66 -246 L 78 -246" stroke="{VERMELHO}" stroke-width="5" stroke-linecap="round"/>'
         f'<path d="M -54 -244 Q -60 -214 -40 -200" stroke="{AZ}" stroke-width="3.4" fill="none" stroke-linecap="round"/>')
    return f'<g transform="translate(0 {dy:.2f})" opacity="{cl(p * 3):.3f}">{s}</g>'


def cena1(t, v):
    s = ''
    # escada (entra de baixo)
    pe = seg(v, -0.4, 0.55)
    a = f'<rect x="-10" y="{ST_Y}" width="{ST_X + 10}" height="400" fill="{CEU_ESC}"/>'
    a += f'<path d="M -10 {ST_Y} L {ST_X} {ST_Y}" stroke="{NOITE}" stroke-width="2.6"/>'
    a += C.escada(ST_X, ST_Y, ST_N, ST_W, ST_H, CEU_ESC, 400)
    fy = ST_Y + ST_N * ST_H
    a += f'<rect x="{ST_X + ST_N * ST_W}" y="{fy}" width="200" height="400" fill="{CEU_ESC}"/><path d="M {ST_X + ST_N * ST_W} {fy} L 372 {fy}" stroke="{NOITE}" stroke-width="2.6"/>'
    s += grp(a, 0, 260 * (1 - E(pe)))
    # cheinho
    x, y, pes, trem, _ = pos_cheinho(v)
    dor = T['descer'] - 0.05
    alivio = T['nem'] + 0.1
    cara = 'feliz' if (v < dor or v > alivio) else 'dor'
    curva = 0.16 * seg(v, dor, 0.3) * (1 - seg(v, alivio, 0.5))
    mao = 0.55 * seg(v, dor, 0.3) * (1 - seg(v, alivio, 0.5))   # mão na lateral, se segurando
    cap = capacete(seg(v, T['radical'] - 0.3, 0.45), v)
    pin = seg(v, -0.3, 0.45)
    s += grp(cheinho2(v, x, y, CH1_SC, cara, curva, mao, cap, pes, trem), 0, 30 * (1 - E(pin)), op=cl(pin * 2))
    # 'ai' a cada vez que o pé da frente pousa
    for i, h in enumerate(LANDS):
        q = seg(v, h - 0.04, 0.22)
        o = 1 - seg(v, h + 0.55, 0.2)
        if q > 0 and o > 0:
            ax, ay = POS1[i + 1]
            s += grp(tag(ax + 46, ay - 146, ('ai', 'ui', 'ai!')[i], q, BRANCO, 13, LARANJA), 0, 0, 1, op=o)
    # título
    pt = seg(v, T['calma'] - 0.3, 0.3)
    if pt < 1:
        g = palavras(180, 162, [('Dia', NOITE), ('seguinte', NOITE)], 30, v, T['dia'] - 0.1, 0.14)
        g += palavras(180, 198, [('ao', NOITE), ('treino.', LARANJA)], 30, v, T['treino'] - 0.15, 0.14)
        s += grp(g, 0, -12 * E(pt), op=1 - pt)
    s += tag(180, 238, 'esporte radical', seg(v, T['esporte'] - 0.05, 0.35) * (1 - seg(v, T['calma'] - 0.3, 0.3)), LARANJA, 15, CREME)
    if v > T['calma'] - 0.2:
        s += palavras(180, 192, [('Calma.', LARANJA)], 34, v, T['calma'] - 0.1)
    s += tag(180, 560, 'Nem sempre é problema.', seg(v, T['nem'] - 0.08, 0.4), BRANCO, 15, AZUL)
    return s


# ------------------------------------------------------------------ cena 2: o normal (e a porta emperrada)
PILL_X = 132
G2 = 472
PORTA = (226, 302, 74, 170)   # x, y, w, h


def porta(p_abre, shake, v):
    x, y, w_, h_ = PORTA
    s = f'<rect x="{x - 8}" y="{y - 8}" width="{w_ + 16}" height="{h_ + 8}" rx="6" fill="{NOITE}"/>'
    s += f'<rect x="{x - 4}" y="{y - 4}" width="{w_ + 8}" height="{h_ + 4}" rx="4" fill="#B33A0C"/>'
    # folha: dobradiça na direita; abrir = estreitar em direção à dobradiça
    k_ = lerp(1, 0.16, p_abre)
    jx = math.sin(v * 60) * 1.6 * shake
    ww = w_ * k_
    fx = x + w_ - ww + jx
    s += f'<rect x="{fx:.2f}" y="{y}" width="{ww:.2f}" height="{h_}" rx="3" fill="{AMARELO_C}" stroke="{NOITE}" stroke-width="3"/>'
    if k_ > 0.3:
        s += f'<rect x="{fx + ww * 0.18:.2f}" y="{y + 16}" width="{ww * 0.64:.2f}" height="56" rx="3" fill="none" stroke="{NOITE}" stroke-width="2.2" opacity=".5"/>'
        s += f'<rect x="{fx + ww * 0.18:.2f}" y="{y + 88}" width="{ww * 0.64:.2f}" height="64" rx="3" fill="none" stroke="{NOITE}" stroke-width="2.2" opacity=".5"/>'
        s += f'<circle cx="{fx + ww * 0.16:.2f}" cy="{y + h_ * 0.55:.2f}" r="4.5" fill="{NOITE}"/>'
    return s


def abertura(v):
    a1, a2, a3 = T['abriu'], T['vezes'], T['destravou']
    p = 0.0
    p = max(p, 0.10 * math.sin(math.pi * seg(v, T['igual'] + 0.75, 0.5)))           # emperrada: quase nada
    p = max(p, 0.42 * math.sin(math.pi * seg(v, a1 - 0.05, 0.55)))                   # 1ª vez
    p = max(p, 0.62 * math.sin(math.pi * seg(v, a2 - 0.15, 0.5)))                    # 2ª vez
    p = max(p, E(seg(v, a3 - 0.1, 0.4)))                                             # destravou
    shake = seg(v, T['igual'] + 0.7, 0.1) * (1 - seg(v, T['igual'] + 1.3, 0.1)) + 0.6 * seg(v, a1 - 0.05, 0.1) * (1 - seg(v, a1 + 0.5, 0.1))
    return p, shake


def cena2(t, v):
    s = ''
    tr = T['igual'] - 0.2
    po = seg(v, tr, 0.3)
    if po < 1:
        g = titulo_badge(180, 214, 'Normal', 38, AMARELO_C, True, seg(v, T['incomodo'] - 0.25, 0.45))
        g += linha(PILL_X, 284, '1 a 2 dias depois', True, seg(v, T['um'] - 0.1, 0.35))
        g += linha(PILL_X, 330, 'Dos dois lados', True, seg(v, T['pega'] - 0.05, 0.35))
        g += linha(PILL_X, 376, 'Espalhado', True, seg(v, T['espalhado'] - 0.1, 0.35))
        g += linha(PILL_X, 422, 'Melhora com movimento', True, seg(v, T['melhora'] - 0.1, 0.35))
        s += grp(g, 0, -14 * E(po), op=1 - po)
    # porta emperrada
    if v > tr:
        s += palavras(180, 206, [('Igual', CREME), ('porta', CREME)], 28, v, tr + 0.05, 0.14)
        s += palavras(180, 240, [('emperrada.', AMARELO_C)], 28, v, tr + 0.4)
        pp = seg(v, tr + 0.1, 0.45)
        pa, sh = abertura(v)
        s += grp(porta(pa, sh, v), 0, 0, B(pp), ox=PORTA[0] + PORTA[2] / 2, oy=PORTA[1] + PORTA[3])
        for t0 in (T['igual'] + 0.75, T['abriu'] - 0.05):
            q = seg(v, t0, 0.25) * (1 - seg(v, t0 + 0.55, 0.2))
            if q > 0:
                s += tag(PORTA[0] - 6, PORTA[1] - 2, 'nhééc', q, BRANCO, 12, AZUL)
        pd = seg(v, T['destravou'] - 0.05, 0.4)
        if pd > 0:
            import fortao as F
            s += grp(F.brilhos(0, 0, 50, 6), PORTA[0] + PORTA[2] / 2, PORTA[1] + PORTA[3] / 2, 0.7 * E(pd))
            s += tag(180, 522, 'destravou!', pd, AMARELO_C, 16, NOITE)
    # chão
    s += f'<path d="M 24 {G2} L 336 {G2}" stroke="rgba(251,248,240,0.55)" stroke-width="2.2" stroke-linecap="round"/>'
    # sabichão andando (o movimento melhora)
    pin = seg(v, T['incomodo'] - 0.3, 0.45)
    xs = 6
    if v > T['destravou'] + 0.15:
        xs = lerp(96, 320, IO(seg(v, T['destravou'] + 0.15, 0.9)))
    elif v > tr:
        xs = lerp(6, 96, IO(seg(v, tr + 0.1, 0.6)))
    ta = t if (v < tr + 0.7 or v > T['destravou'] + 0.15) else 0.42
    s += grp(art('anda', xs, G2 - 168 + 6, 124, 168, ta), 0, 0, B(pin), ox=xs + 62, oy=G2)
    return s


# ------------------------------------------------------------------ cena 3: o sinal de alerta
G3 = 472
CH3_X, CH3_SC = 70, 0.52


def anel(x, y, p, v):
    if p <= 0: return ''
    s = ''
    for i in range(2):
        q = (v * 1.1 + i / 2) % 1
        s += f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{7 + 16 * q:.2f}" fill="none" stroke="{VERMELHO}" stroke-width="{3 * (1 - q):.2f}" opacity="{(1 - q) * cl(p * 2):.3f}"/>'
    s += f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{6.5 * B(p):.2f}" fill="{VERMELHO}" stroke="{NOITE}" stroke-width="2.4"/>'
    return s


def cena3(t, v):
    s = ''
    s += titulo_badge(180, 214, 'Alerta', 38, LARANJA, False, seg(v, T['alerta'] - 0.2, 0.45))
    s += linha(PILL_X, 284, 'Um ponto só', False, seg(v, T['ponto'] - 0.1, 0.35))
    s += linha(PILL_X, 330, 'De um lado', False, seg(v, T['geralmente'] + 0.3, 0.35))
    s += linha(PILL_X, 376, 'Piora correndo', False, seg(v, T['piora'] - 0.1, 0.35))
    s += linha(PILL_X, 422, 'Não melhora aquecendo', False, seg(v, T['naomelhora'] - 0.1, 0.35))
    s += f'<path d="M 24 {G3} L 336 {G3}" stroke="rgba(20,41,111,0.35)" stroke-width="2.2" stroke-linecap="round"/>'
    pin = seg(v, T['sinal'] - 0.4, 0.45)
    olha = seg(v, T['ponto'] - 0.2, 0.4)
    cara = 'olhando' if olha > 0.5 else 'feliz'
    s += grp(cheinho(v, CH3_X, G3, CH3_SC, cara, 0.22 * olha, 'solta', 0.0), 0, 0, B(pin), ox=CH3_X, oy=G3)
    # um ponto só, de um lado: joelho da frente
    kx, ky = CH3_X + (10 + 6 * 0.22 * olha) * CH3_SC, G3 - 58 * CH3_SC
    s += anel(kx + 4, ky, seg(v, T['ponto'] - 0.05, 0.35), v)
    return s


# ------------------------------------------------------------------ cena 4: três sinais pra parar
def cartao_num(x, y, w_, h_, n, label, p, size=15):
    if p <= 0: return ''
    c = rrect(x, y, w_, h_, 16, BRANCO, NOITE, 3, (4, 5))
    c += f'<circle cx="{x + 28}" cy="{y + h_ / 2}" r="15" fill="{AMARELO_C}" stroke="{NOITE}" stroke-width="2.6"/>'
    c += text(x + 28, y + h_ / 2 + 5.4, str(n), 15, 800, NOITE, 'middle', 0)
    c += text(x + 54, y + h_ / 2 + size * 0.36, label, size, 800, AZUL, 'start', -0.03)
    return grp(c, 0, 10 * (1 - E(p)), lerp(0.9, 1, B(p)), op=cl(p * 2), ox=x + w_ / 2, oy=y + h_ / 2)


def cena4(t, v):
    s = ''
    s += palavras(180, 206, [('Três', AMARELO_C), ('sinais', CREME)], 32, v, T['tres'] - 0.1, 0.14)
    s += palavras(180, 244, [('pra', CREME), ('parar:', CREME)], 32, v, T['parar'] - 0.35, 0.14)
    x, w_, h_ = 38, 284, 54
    s += cartao_num(x, 282, w_, h_, 1, 'Piora durante a corrida', seg(v, T['piora2'] - 0.12, 0.35))
    s += cartao_num(x, 348, w_, h_, 2, 'Muda o seu jeito de pisar', seg(v, T['muda'] - 0.12, 0.35))
    s += cartao_num(x, 414, w_, h_, 3, 'Não melhora em alguns dias', seg(v, T['naomelhora2'] - 0.12, 0.35), 14.5)
    return s


# ------------------------------------------------------------------ cena 5: descansa, procura um profissional; bancar o herói
G5 = 472


def capa(v, murcha):
    """capa vermelha atrás do cheinho (coordenadas do boneco, olhando para a direita)."""
    wv = 9 * math.sin(v * 8) * (1 - murcha)
    tx, ty = lerp(-128, -92, murcha), lerp(-116, -74, murcha) + wv
    bx, by = lerp(-34, -26, murcha), lerp(-80, -78, murcha)
    d = (f'M -30 -206 Q 4 -214 30 -200 L {bx:.2f} {by:.2f} '
         f'Q {lerp(bx, tx, 0.3):.2f} {lerp(by, ty, 0.3) + 14 - wv:.2f} {lerp(bx, tx, 0.55):.2f} {lerp(by, ty, 0.55):.2f} '
         f'Q {lerp(bx, tx, 0.8):.2f} {lerp(by, ty, 0.8) + 14 + wv * 0.5:.2f} {tx:.2f} {ty:.2f} '
         f'Q {lerp(-96, -70, murcha):.2f} {lerp(-206, -170, murcha):.2f} -30 -206 Z')
    return f'<path d="{d}" fill="{VERMELHO}" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>'


def calendario(cx, cy, v, t0, p):
    if p <= 0: return ''
    w_, h_ = 104, 98
    x, y = cx - w_ / 2, cy - h_ / 2
    c = rrect(x, y, w_, h_, 12, BRANCO, NOITE, 3, (4, 5))
    c += f'<path d="M {x + 1.5} {y + 26} L {x + 1.5} {y + 12} Q {x + 1.5} {y + 1.5} {x + 12} {y + 1.5} L {x + w_ - 12} {y + 1.5} Q {x + w_ - 1.5} {y + 1.5} {x + w_ - 1.5} {y + 12} L {x + w_ - 1.5} {y + 26} Z" fill="{VERMELHO}"/>'
    c += f'<path d="M {x} {y + 26} L {x + w_} {y + 26}" stroke="{NOITE}" stroke-width="3"/>'
    for i in (0, 1):
        c += f'<rect x="{x + 26 + i * 44}" y="{y - 7}" width="8" height="16" rx="4" fill="{NOITE}"/>'
    n = 0
    for r in range(3):
        for col in range(4):
            gx, gy = x + 16 + col * 24, y + 40 + r * 20
            c += f'<rect x="{gx - 7}" y="{gy - 6}" width="14" height="12" rx="3" fill="#D3D9EE"/>'
            q = seg(v, t0 + n * 0.13, 0.15)
            if q > 0:
                k_ = 5 * E(q)
                c += f'<path d="M {gx - k_:.2f} {gy - k_:.2f} L {gx + k_:.2f} {gy + k_:.2f} M {gx + k_:.2f} {gy - k_:.2f} L {gx - k_:.2f} {gy + k_:.2f}" stroke="{VERMELHO}" stroke-width="2.6" stroke-linecap="round"/>'
            n += 1
    return grp(c, 0, 0, B(p), ox=cx, oy=cy + h_ / 2)


def icone_card(x, y, w_, h_, ic, linhas, p, size=16):
    if p <= 0: return ''
    c = rrect(x, y, w_, h_, 16, BRANCO, NOITE, 3, (4, 5))
    c += ic(x + 32, y + h_ / 2)
    n = len(linhas)
    for i, ln in enumerate(linhas):
        c += text(x + 62, y + h_ / 2 + size * 0.36 + (i - (n - 1) / 2) * size * 1.2, ln, size, 800, AZUL, 'start', -0.03)
    return grp(c, -16 * (1 - E(p)), 0, 1, op=cl(p * 2))


def ic_zz(cx, cy):
    return f'<circle cx="{cx}" cy="{cy}" r="19" fill="#FFF3C4" stroke="{NOITE}" stroke-width="2.4"/>' + C.zz(cx, cy + 1, 1.25, 1.0, AZUL)


def ic_cruz(cx, cy):
    return (f'<circle cx="{cx}" cy="{cy}" r="19" fill="{VERDE}" stroke="{NOITE}" stroke-width="2.4"/>'
            f'<path d="M {cx} {cy - 9} L {cx} {cy + 9} M {cx - 9} {cy} L {cx + 9} {cy}" stroke="{BRANCO}" stroke-width="5.5" stroke-linecap="round"/>')


def cena5(t, v):
    s = ''
    tb = T['bancar'] - 0.3
    po = seg(v, tb, 0.3)
    if po < 1:
        g = palavras(180, 214, [('Nesses', NOITE), ('casos:', NOITE)], 30, v, T['nesses'] - 0.1, 0.14)
        g += icone_card(46, 252, 268, 62, ic_zz, ['Descansa'], seg(v, T['descansa'] - 0.12, 0.35), 18)
        g += icone_card(46, 330, 268, 62, ic_cruz, ['Procura um', 'profissional'], seg(v, T['procura'] - 0.12, 0.35), 16)
        g += tag(180, 436, 'pra avaliar', seg(v, T['avaliar'] - 0.1, 0.35), LARANJA, 15, CREME)
        s += grp(g, 0, -14 * E(po), op=1 - po)
    tb2 = tb + 0.3
    if v > tb2:
        s += palavras(180, 214, [('Bancar', NOITE), ('o', NOITE), ('herói?', LARANJA)], 30, v, tb2, 0.14)
        s += f'<path d="M 24 {G5} L 336 {G5}" stroke="rgba(20,41,111,0.35)" stroke-width="2.2" stroke-linecap="round"/>'
        pin = seg(v, tb2, 0.4)
        murcha = E(seg(v, T['aumentar'] - 0.1, 0.7))
        cara = 'feliz' if murcha < 0.4 else 'cansado'
        peito = 1 + 0.04 * (1 - murcha)
        ch = cheinho(v, 112, G5, 0.5 * peito, cara, 0.0, 'solta', 0.0, '', 1.0, capa(v, murcha))
        s += grp(ch, 0, 0, B(pin), ox=112, oy=G5)
        if murcha < 0.3:
            import fortao as F
            s += grp(F.brilhos(0, 0, 84, 7), 112, G5 - 70, 0.62 * E(pin) * (1 - murcha / 0.3))
        pc = seg(v, T['aumentar'] - 0.15, 0.4)
        s += calendario(262, 386, v, T['aumentar'] + 0.2, pc)
        s += tag(180, 524, 'mais tempo parado', seg(v, T['tempo'] - 0.1, 0.35), BRANCO, 15, AZUL)
    return s


# ------------------------------------------------------------------ fecho: logo, frase, tela do dia de descanso e botão pequeno
def tela_descanso(sx, sy, sw_, sh_, v, t):
    M_ = 12
    s = f'<rect x="{sx}" y="{sy}" width="{sw_}" height="{sh_}" fill="{CREME}"/>'
    # balão do Joelho
    s += art('joelho', sx + M_ - 4, sy + 26, 46, 52, t)
    bx, by, bw, bh = sx + 56, sy + 14, sw_ - 56 - M_, 58
    s += (f'<path d="M {bx + 3 + 12} {by + 3} L {bx + 3 + bw - 12} {by + 3} Q {bx + 3 + bw} {by + 3} {bx + 3 + bw} {by + 3 + 12} L {bx + 3 + bw} {by + 3 + bh - 12} '
          f'Q {bx + 3 + bw} {by + 3 + bh} {bx + 3 + bw - 12} {by + 3 + bh} L {bx + 3 + 4} {by + 3 + bh} Q {bx + 3} {by + 3 + bh} {bx + 3} {by + 3 + bh - 4} L {bx + 3} {by + 3 + 12} '
          f'Q {bx + 3} {by + 3} {bx + 3 + 12} {by + 3} Z" fill="{AZUL}"/>')
    s += (f'<path d="M {bx + 12} {by} L {bx + bw - 12} {by} Q {bx + bw} {by} {bx + bw} {by + 12} L {bx + bw} {by + bh - 12} '
          f'Q {bx + bw} {by + bh} {bx + bw - 12} {by + bh} L {bx + 4} {by + bh} Q {bx} {by + bh} {bx} {by + bh - 4} L {bx} {by + 12} '
          f'Q {bx} {by} {bx + 12} {by} Z" fill="{BRANCO}" stroke="{AZUL}" stroke-width="2"/>')
    ph = E(seg(v, T['corpo'] - 0.1, 0.5))
    if ph > 0:
        hw = tw('fica forte.', 9.6, 600, -0.01) + 6
        s += f'<rect x="{bx + 6}" y="{by + 39}" width="{hw * ph:.2f}" height="13" rx="3" fill="{AMARELO_C}"/>'
    for i, ln in enumerate(['Hoje é descanso. É no', 'descanso que o corpo', 'fica forte.']):
        s += text(bx + 9, by + 17 + i * 15, ln, 9.6, 600, AZUL, 'start', -0.01)
    # semana
    wy = sy + 96
    s += text(sx + M_, wy + 4, 'Semana 3 de 14', 9.4, 800, AZUL, 'start', -0.02)
    tx0 = sx + M_ + tw('Semana 3 de 14', 9.4, 800, -0.02) + 8
    tw_ = sx + sw_ - M_ - tx0
    s += f'<rect x="{tx0:.2f}" y="{wy - 4}" width="{tw_:.2f}" height="9" rx="4.5" fill="{AREIA}" stroke="{AZUL}" stroke-width="2"/>'
    s += f'<rect x="{tx0 + 1:.2f}" y="{wy - 3}" width="{tw_ * 0.17:.2f}" height="7" rx="3.5" fill="{VERDE}"/>'
    # bolinhas das sessões
    dy_ = wy + 22
    for i in range(3):
        cx = sx + M_ + 10 + i * 26
        fill = VERDE if i < 2 else BRANCO
        s += f'<circle cx="{cx}" cy="{dy_}" r="10" fill="{fill}" stroke="{AZUL}" stroke-width="2"/>'
        s += text(cx, dy_ + 3.4, '✓' if i < 2 else '3', 9, 800, BRANCO if i < 2 else AZUL, 'middle', 0)
    # cartão do dia
    cy0 = sy + 144
    pd = seg(v, T['descanso'] - 0.1, 0.4)
    pul = 1 + 0.05 * math.sin(math.pi * pd)
    c = rrect(sx + M_, cy0, sw_ - 2 * M_, 58, 14, BRANCO, AZUL, 2, (3, 3))
    c += rrect(sx + M_ + 12, cy0 + 12, 34, 34, 10, VERDE, AZUL, 2, None)
    c += text(sx + M_ + 29, cy0 + 34, 'D', 15, 800, CREME, 'middle', 0)
    c += text(sx + M_ + 56, cy0 + 34, 'Hoje: descanso', 13, 800, AZUL, 'start', -0.03)
    s += grp(c, 0, 0, pul, ox=sx + sw_ / 2, oy=cy0 + 29)
    return s


def celular(cx, cy, sc, t, v):
    if sc <= 0.001: return ''
    W_, H_ = 222, 236
    x0, y0 = -W_ / 2, -H_ / 2
    BZ = 4.5
    s = rrect(x0, y0, W_, H_, 28, '#10183A', NOITE, 2, (5, 6))
    sx, sy, sw_, sh_ = x0 + BZ, y0 + BZ, W_ - 2 * BZ, H_ - 2 * BZ
    s += f'<clipPath id="cel"><rect x="{sx}" y="{sy}" width="{sw_}" height="{sh_}" rx="24"/></clipPath>'
    s += f'<g clip-path="url(#cel)">{tela_descanso(sx, sy, sw_, sh_, v, t)}</g>'
    return grp(s, cx, cy, sc)


LOGO_TOP, CEL_Y, CEL_SC, BTN_Y = 94, 362, 1.06, 522
BTN, BTN_TXT = AMARELO_C, NOITE
T_BTN = T['plano'] - 0.2


def botao(v, t0):
    fs, hh = 14, 34
    lw = tw('Começar hoje', fs, 800, -0.02)
    aw = 12
    bw_ = lw + 8 + aw + 40
    bt = rrect(-bw_ / 2, -hh / 2, bw_, hh, hh / 2, BTN, NOITE, 2.5, (3, 4))
    x0 = -bw_ / 2 + 20
    bt += text(x0, fs * 0.36, 'Começar hoje', fs, 800, BTN_TXT, 'start', -0.02)
    ax_ = x0 + lw + 8
    bt += (f'<path d="M {ax_:.2f} 0 L {ax_ + aw:.2f} 0 M {ax_ + aw - 4.5:.2f} -4.5 L {ax_ + aw:.2f} 0 L {ax_ + aw - 4.5:.2f} 4.5" '
           f'fill="none" stroke="{BTN_TXT}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>')
    pb = seg(v, t0, 0.5)
    pulse = 1 + 0.035 * max(0, math.sin((v - t0 - 0.6) * 4.2)) if v > t0 + 0.6 else 1
    return grp(bt, 180, BTN_Y, B(pb) * pulse)


def fecho(t, v):
    s = logo(180, LOGO_TOP, 34, t=v, t0=FECHO + 0.05)
    po = seg(v, T['no'] - 0.3, 0.3)
    if po < 1:
        g = palavras(180, 318, [('Ouvir', CREME), ('o', CREME), ('corpo', CREME)], 28, v, T['ouvir'] - 0.05, 0.16)
        g += palavras(180, 354, [('também', CREME), ('é', CREME), ('treino.', AMARELO_C)], 28, v, T['tambem'] - 0.1, 0.16)
        s += grp(g, 0, -14 * E(po), op=1 - po)
    pcel = seg(v, T['no'] - 0.1, 0.5)
    s += celular(180, CEL_Y, CEL_SC * B(pcel), t, v)
    s += botao(v, T_BTN)
    return s


FUN = {'s1': cena1, 's2': cena2, 's3': cena3, 's4': cena4, 's5': cena5, 'fecho': fecho}


def mini(kind, op=1.0, dy=0.0):
    if op <= 0: return ''
    if kind == 'A':
        return f'<g opacity="{op:.3f}">{logo(180, 96 + dy, 23, LARANJA, NOITE, sw=2)}</g>'
    return f'<g opacity="{op:.3f}">{logo(180, 96 + dy, 23, AMARELO_C, sw=2)}</g>'


def mini_state(v):
    pin = seg(v, CENAS[1][1] - 0.1, 0.45)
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
    out.append(mini(prev, mop, mdy + DY))
    if prev != kind:
        p = E(seg(v, CENAS[cur][1] - 0.15, 0.6))
        out.append(f'<clipPath id="wp"><circle cx="{WIPE_C[0]}" cy="{WIPE_C[1]}" r="{430 * p:.2f}"/></clipPath>')
        out.append(f'<g clip-path="url(#wp)">{bg(kind)}{mini(kind, mop, mdy + DY)}</g>')
    for nome, a, b, _ in CENAS:
        if v < a - 0.3 or v > b + 0.35: continue
        if nome == 'fecho':
            out.append(FUN[nome](t, v))
        elif nome == 's1':
            out.append(grp(FUN[nome](t, v), whip(v, -5, b), 0))
        else:
            dx = whip(v, a, b)
            if abs(dx) > 400: continue
            out.append(grp(FUN[nome](t, v), dx, DY))
    out.append('</svg>')
    return ''.join(out)
