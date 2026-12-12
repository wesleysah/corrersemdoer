"""Motion 'Correr deixa magrelo?' (Correr Sem Doer). Laranja e azul intercalados.
Personagens: cheinho laranja (o que não sabe), sabichão amarelo (o que sabe), maratonista fortão (sarado, loiro, 3 medalhas)
e um corredor de elite fininho. Cada quadro é função pura do tempo t. Tempos em v = tempo do arquivo da narração."""
import sys, math, json, random
sys.path.insert(0, '/home/user/cdm')
from lib import *
import base as Bs
from base import tag, palco, whip, Passada, chao_corre, tenis_icone, balao_fala, WIPE_C
import fortao as F
Bs.FONES = False
Bs.ETIQUETA = False
DY = 16  # desce o bloco das cenas 2 a 6 para centralizar na altura

OFF = 0.25
MK = json.load(open('/home/user/cdm/marcas.json'))
M = {p[0]: p[1] for p in MK['palavras']}
VOZ_DUR = MK['duracao']
DUR = OFF + VOZ_DUR + 1.9

FECHO = M['Correr e ter shape'] - 0.17
CENAS = [('s1', -1.0, 4.85, 'L'), ('s2', 4.85, 9.35, 'A'), ('s3', 9.35, 12.7, 'L'), ('s4', 12.7, 19.15, 'A'),
         ('s5', 19.15, 24.7, 'L'), ('s6', 24.7, FECHO, 'A'), ('fecho', FECHO, 999, 'L')]
BTN, BTN_TXT = AMARELO_C, NOITE
LINHA = 'rgba(251,248,240,0.55)'


def k(t):
    return t - OFF


CORRE = dict(k=1, T=0.62, Lland=28, Lpush=40, lift=34, heel=8, vel=300)


def traco(x0, x1, y, p, col=LINHA, sw=2.2):
    if p <= 0: return ''
    xe = lerp(x0, x1, E(p))
    return f'<path d="M {x0:.2f} {y:.2f} L {xe:.2f} {y:.2f}" stroke="{col}" stroke-width="{sw}" stroke-linecap="round"/>'


def linhas_vel(x, y, p, n=3, col=CREME, op=0.6):
    if p <= 0: return ''
    s = ''
    for i in range(n):
        L = (26 + 10 * (i % 2)) * E(p)
        yy = y + i * 16
        xo = x - 8 * i
        s += f'<path d="M {xo - L:.2f} {yy:.2f} L {xo:.2f} {yy:.2f}" stroke="{col}" stroke-width="3" stroke-linecap="round" opacity="{op:.3f}"/>'
    return s


def palavras(cx, base, ws, size, v, t0, step=0.12, ls=-0.045):
    """uma linha centralizada, palavras entrando em sequência."""
    return words_line(cx, base, ws, size, 800, ls, [seg(v, t0 + i * step, 0.3) for i in range(len(ws))])


# ------------------------------------------------------------------ ícones
def prato_icone(cx, cy, sc=1.0):
    s = (f'<ellipse cx="0" cy="3" rx="22" ry="7" fill="{NOITE}" opacity=".25"/>'
         f'<circle cx="0" cy="0" r="19" fill="{BRANCO}" stroke="{AZUL}" stroke-width="3"/>'
         f'<circle cx="0" cy="0" r="12.5" fill="none" stroke="#D3D9EE" stroke-width="2"/>'
         f'<path d="M -9 2 Q -8 -9 2 -8 Q 0 2 -9 2 Z" fill="{VERDE}" stroke="{AZUL}" stroke-width="2"/>'
         f'<circle cx="5" cy="2" r="5.2" fill="{LARANJA_V}" stroke="{AZUL}" stroke-width="2"/>'
         f'<rect x="-5" y="4" width="9" height="5" rx="2" fill="#C98A4B" stroke="{AZUL}" stroke-width="1.8"/>')
    return f'<g transform="translate({cx:.2f} {cy:.2f}) scale({sc})">{s}</g>'


def halter_icone(cx, cy, sc=1.0):
    s = (f'<rect x="-17" y="-2.5" width="34" height="5" rx="2.5" fill="#9AA6D6" stroke="{AZUL}" stroke-width="2.4"/>'
         f'<rect x="-24" y="-12" width="9" height="24" rx="3" fill="{AZUL}" stroke="{AZUL}" stroke-width="2.4"/>'
         f'<rect x="15" y="-12" width="9" height="24" rx="3" fill="{AZUL}" stroke="{AZUL}" stroke-width="2.4"/>'
         f'<rect x="-29" y="-7" width="6" height="14" rx="2" fill="{LARANJA_V}" stroke="{AZUL}" stroke-width="2.4"/>'
         f'<rect x="23" y="-7" width="6" height="14" rx="2" fill="{LARANJA_V}" stroke="{AZUL}" stroke-width="2.4"/>')
    return f'<g transform="translate({cx:.2f} {cy:.2f}) scale({sc})">{s}</g>'


def bolha(cx, cy, r, icon, p):
    """círculo creme com sombra e um ícone dentro (entra com mola)."""
    if p <= 0: return ''
    s = f'<circle cx="{cx + 4}" cy="{cy + 5}" r="{r}" fill="{NOITE}"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="{CREME}" stroke="{NOITE}" stroke-width="3"/>'
    s += icon
    return grp(s, 0, 0, B(p), ox=cx, oy=cy)


# ------------------------------------------------------------------ cena 1: o cheinho vê o fortão passar e cochicha
G1 = 466


def _pf1(v):
    return dict(CORRE, k=1, T=0.5, Lland=32, Lpush=46, lift=44, vel=300)


PF1 = Passada(-1.5, 6.0, _pf1)


def cena1(t, v):
    s = ''
    s += traco(36, 324, G1, seg(v, -0.1, 0.6))
    # cheinho parado, olhando (arte 'amarelo')
    pc = seg(v, -0.15, 0.45)
    ch = art('amarelo', 196, G1 - 178, 140, 178, t)
    # olha para o lado do fortão: leve inclinação enquanto ele passa
    tilt = -4 * seg(v, 0.2, 0.5) * (1 - seg(v, 1.9, 0.5))
    s += grp(ch, 0, 0, B(pc), rot=tilt, ox=266, oy=G1)
    # fortão passa correndo, sorrindo (da esquerda para a direita, por trás do cheinho? não: na frente, mais embaixo)
    xf = lerp(-90, 450, cl((v + 0.1) / 2.6))
    if -80 < xf < 440:
        s += linhas_vel(xf - 34, G1 - 118, 1.0, 3, CREME, 0.55)
        s += F.corredor(PF1, v, xf, G1 + 8, 0.54)
    # cochicho do cheinho
    pb = seg(v, M['Se'] - 0.12, 0.35)
    po = seg(v, M['Calma'] - 0.15, 0.25)
    if pb > 0 and po < 1:
        inner = (text(148, 236, 'Se eu correr,', 17, 800, AZUL, 'middle', -0.04)
                 + text(148, 258, 'vou sumir.', 17, 800, LARANJA, 'middle', -0.04, op=E(seg(v, M['sumir'] - 0.1, 0.3))))
        s += grp(balao_fala(62, 212, 172, 60, (226, 300), inner, 1.0), 0, 0, B(pb), op=1 - po, ox=226, oy=300)
        # gotinha de preocupação
        pg = seg(v, M['sumir'], 0.4)
        if pg > 0:
            s += grp(f'<path d="M 314 {G1 - 166} Q 322 {G1 - 150} 314 {G1 - 144} Q 306 {G1 - 150} 314 {G1 - 166} Z" fill="#8CCBEF" stroke="{NOITE}" stroke-width="2.6" stroke-linejoin="round"/>',
                     0, 6 * E(pg), op=(1 - po))
    # título
    t0 = M['Correr deixa magrelo']
    s += palavras(180, 186, [('Correr', CREME), ('deixa', CREME)], 34, v, t0 - 0.05, 0.14)
    s += palavras(180, 224, [('magrelo?', AMARELO_C)], 34, v, t0 + 0.55)
    return s


# ------------------------------------------------------------------ cena 2: o mito do corpo fininho
G2 = 452
PFINO = Passada(3.0, 11.0, lambda v: dict(CORRE, k=1, T=0.42, Lland=34, Lpush=50, lift=46, vel=320))


def cena2(t, v):
    s = ''
    a = M['Aquele corpo fininho']
    nao = M['Não é você']
    po = seg(v, nao - 0.25, 0.25)
    if po < 1:
        g = palavras(180, 212, [('Aquele', CREME), ('corpo', CREME)], 26, v, a, 0.14)
        g += palavras(180, 242, [('fininho...', AMARELO_C)], 26, v, a + 0.45)
        s += grp(g, 0, -12 * E(po), op=1 - po)
    if v > nao - 0.1:
        s += palavras(180, 228, [('Não', AMARELO_C), ('é', AMARELO_C), ('você.', AMARELO_C)], 34, v, nao - 0.05, 0.14)
    # o corredor de elite correndo sem parar
    pin = seg(v, a - 0.1, 0.45)
    s += chao_corre(70, 290, G2, PFINO.dist(v) * 0.6, cl(pin * 2), CREME, 30)
    dim = lerp(1, 0.55, E(seg(v, nao - 0.1, 0.4)))
    s += grp(F.corredor(PFINO, v, 172, G2, 0.62, tipo='fino'), 0, 26 * (1 - E(pin)), op=cl(pin * 2) * dim)
    # contador
    pm = seg(v, M['maratona por dia'] - 0.6, 0.4)
    s += tag(180, 494, 'quase 42 km por dia', pm * (1 - 0.0), BRANCO, 14, AZUL)
    return s


# ------------------------------------------------------------------ cena 3: correr e treinar força não brigam
G3 = 462


def cena3(t, v):
    s = ''
    c0 = M['Correr e treinar força']
    s += palavras(180, 206, [('Correr', CREME), ('e', CREME), ('força', AMARELO_C)], 30, v, c0, 0.16)
    s += palavras(180, 240, [('não', CREME), ('brigam.', CREME)], 30, v, M['não brigam'] - 0.05, 0.16)
    pp = seg(v, c0 - 0.1, 0.45)
    s += palco(180, G3 - 2, 84, B(pp) * 0) if False else ''
    s += traco(70, 290, G3, seg(v, c0 - 0.2, 0.5))
    # brilho atrás do fortão no 'não brigam'
    pb = seg(v, M['não brigam'], 0.4)
    if pb > 0:
        s += grp(F.brilhos(0, -236, 88, 7), 180, G3, 0.62 * E(pb), ox=0, oy=0)
    pin = seg(v, c0 - 0.05, 0.45)
    flex = 1 + 0.025 * math.sin((v - c0) * 9) * seg(v, M['não brigam'], 0.3)
    s += grp(f'<g transform="translate(180 {G3}) scale(0.62)">{F.comemora()}</g>', 0, 0, B(pin) * flex, ox=180, oy=G3)
    # tênis e halter, um de cada lado
    s += bolha(62, 352, 28, tenis_icone(58, 352, 0.82), seg(v, c0 + 0.1, 0.4))
    s += bolha(298, 352, 28, halter_icone(298, 352, 0.82), seg(v, c0 + 0.9, 0.4))
    s += tag(180, 504, 'Um ajuda o outro.', seg(v, M['Um ajuda o outro'] - 0.05, 0.4), BRANCO, 15, AZUL)
    return s


# ------------------------------------------------------------------ cena 4: o sabichão mostra o que deixa magrelo de verdade
CARTOES4 = [('Comer pouco', 'Comer pouco'), ('Pouca proteína', 'pouca proteína'), ('Zero musculação', 'zero musculação')]


def cartao_x(x, y, w, h, label, p, size=15):
    if p <= 0: return ''
    c = rrect(x, y, w, h, 14, BRANCO, NOITE, 3, (4, 5))
    c += badge(x + 22, y + h / 2, False, 12, 2.6)
    c += text(x + 42, y + h / 2 + size * 0.36, label, size, 800, AZUL, 'start', -0.03)
    return grp(c, 0, 10 * (1 - E(p)), lerp(0.9, 1, B(p)), op=cl(p * 2), ox=x + w / 2, oy=y + h / 2)


def cena4(t, v):
    s = ''
    a = M['Sabe o que deixa magrelo']
    s += palavras(180, 206, [('Sabe', CREME), ('o', CREME), ('que', CREME), ('deixa', CREME)], 24, v, a, 0.11)
    s += palavras(180, 236, [('magrelo', AMARELO_C), ('de', CREME), ('verdade?', CREME)], 24, v, a + 0.55, 0.14)
    # sabichão à esquerda
    ps = seg(v, a - 0.05, 0.45)
    s += grp(art('anda', 2, 290, 140, 172, t), 0, 0, B(ps), ox=73, oy=462)
    s += traco(24, 336, 462, seg(v, a - 0.1, 0.5))
    # três plaquinhas
    for i, (lb, key) in enumerate(CARTOES4):
        s += cartao_x(138, 280 + i * 60, 194, 46, lb, seg(v, M[key] - 0.1, 0.35))
    # 'Aí sim.'
    pa = seg(v, M['Aí sim'] - 0.08, 0.4)
    s += tag(180, 504, 'Aí sim.', pa, AMARELO_C, 16, NOITE)
    return s


# ------------------------------------------------------------------ cena 5: a receita
RECEITA = [('Comida de verdade', 'comida de verdade', prato_icone), ('Musculação na semana', 'musculação na semana', halter_icone),
           ('Corrida leve', 'corrida leve', tenis_icone)]


def cena5(t, v):
    s = ''
    a = M['A receita é simples']
    s += palavras(180, 206, [('A', CREME), ('receita', AMARELO_C)], 28, v, a, 0.12)
    s += palavras(180, 238, [('é', CREME), ('simples:', CREME)], 28, v, a + 0.5, 0.14)
    x, w, h = 58, 244, 52
    for i, (lb, key, ic) in enumerate(RECEITA):
        y = 274 + i * 64
        p = seg(v, M[key] - 0.12, 0.35)
        if p <= 0: continue
        c = rrect(x, y, w, h, 16, BRANCO, NOITE, 3, (4, 5))
        c += f'<circle cx="{x + 28}" cy="{y + h / 2}" r="19" fill="#FFF1C2"/>'
        c += ic(x + 27 if ic is not tenis_icone else x + 25, y + h / 2 + (0 if ic is not tenis_icone else 1), 0.62 if ic is not halter_icone else 0.6)
        c += text(x + 56, y + h / 2 + 5.4, lb, 15, 800, AZUL, 'start', -0.03)
        s += grp(c, -16 * (1 - E(p)), 0, 1, op=cl(p * 2))
    s += tag(180, 504, 'no seu plano', seg(v, M['no seu plano'] - 0.08, 0.4), AMARELO_C, 16, NOITE)
    return s


# ------------------------------------------------------------------ cena 6: a força ainda faz você correr melhor
G6 = 466
PCH6 = Passada(22.0, 30.0, lambda v: dict(CORRE, k=1, T=0.62, Lland=24, Lpush=34, lift=26, vel=240))
PFO6 = Passada(22.0, 30.0, lambda v: dict(CORRE, k=1, T=0.5, Lland=32, Lpush=46, lift=44, vel=300))


def cena6(t, v):
    s = ''
    a = M['E a força']
    s += palavras(180, 206, [('E', CREME), ('a', CREME), ('força', AMARELO_C), ('ainda', CREME), ('faz', CREME)], 24, v, a, 0.11)
    s += palavras(180, 236, [('você', CREME), ('correr', CREME), ('melhor.', AMARELO_C)], 24, v, M['correr melhor'] - 0.35, 0.15)
    pin = seg(v, a - 0.15, 0.45)
    s += chao_corre(40, 320, G6, PFO6.dist(v) * 0.42, cl(pin * 2), CREME, 30)
    # cheinho correndo no ritmo dele
    s += grp(Bs.corredor(PCH6, v, 118, G6, 0.42, gordo=True, cara='feliz'), 0, 0, B(pin), ox=118, oy=G6)
    # fortão vem de trás e passa sorrindo
    xf = lerp(-70, 262, IO(seg(v, a + 0.15, 1.5)))
    if xf > -60:
        s += linhas_vel(xf - 32, G6 - 110, seg(v, a + 0.2, 0.3), 3, CREME, 0.55)
        s += F.corredor(PFO6, v, xf, G6 + 8, 0.44)
    # positivo do fortão ao passar
    s += tag(xf + 2, G6 - 150, 'bora!', seg(v, a + 1.3, 0.35) * (1 if xf > 200 else 0), BRANCO, 12, AZUL)
    return s


# ------------------------------------------------------------------ fecho: logo, frase, tela do app e botão pequeno
T_ZERO, T_CINCO = M['Começa no seu ritmo'] + 0.45, M['Começa no seu ritmo'] + 1.0


def tela_plano(sx, sy, sw_, sh_, v, t):
    M_ = 14
    s = f'<rect x="{sx}" y="{sy}" width="{sw_}" height="{sh_}" fill="{CREME}"/>'
    ew = tw('SEU PLANO ESTÁ PRONTO', 6.6, 800, 0.12) + 14
    s += f'<rect x="{sx + M_}" y="{sy + 16}" width="{ew:.2f}" height="12.5" rx="6.25" fill="{AZUL}"/>'
    s += text(sx + M_ + 7, sy + 24.6, 'SEU PLANO ESTÁ PRONTO', 6.6, 800, CREME, 'start', 0.12)
    s += text(sx + M_, sy + 48, 'Você começa na', 13.5, 800, AZUL, 'start', -0.03)
    s += text(sx + M_, sy + 64, 'semana 1 de 14.', 13.5, 800, AZUL, 'start', -0.03)
    s += text(sx + M_, sy + 80, 'Subida devagar, sem paredão.', 8.2, 600, '#34479A', 'start', -0.01)
    cy0 = sy + 92
    pz = seg(v, T_ZERO, 0.4)
    c = rrect(sx + M_, cy0, sw_ - 2 * M_, 56, 12, BRANCO, AZUL, 2, (3, 3))
    c += text(sx + M_ + 10, cy0 + 15, 'Primeiro treino', 8.2, 600, '#34479A', 'start', -0.01)
    if pz > 0:
        c += f'<rect x="{sx + M_ + 6}" y="{cy0 + 20}" width="{(sw_ - 2 * M_ - 12) * E(pz):.2f}" height="30" rx="7" fill="{AMARELO_C}" opacity=".9"/>'
    c += text(sx + M_ + 10, cy0 + 32, '6× 1 min correndo', 10, 800, AZUL, 'start', -0.02)
    c += text(sx + M_ + 10, cy0 + 45, '+ 2 min caminhando', 10, 800, AZUL, 'start', -0.02)
    s += c
    ry = sy + 172
    n, g = 14, 2.5
    bw = (sw_ - 2 * M_ - 34 - (n - 1) * g) / n
    pc = E(seg(v, T_CINCO - 0.5, 0.9))
    s += text(sx + M_, ry - 6, 'Semana 1', 7.6, 800, AZUL, 'start', -0.01)
    for i in range(n):
        on = i == 0 or (i + 0.5) / n <= pc
        s += f'<rect x="{sx + M_ + i * (bw + g):.2f}" y="{ry}" width="{bw:.2f}" height="9" rx="3" fill="{LARANJA if on else "#D3D9EE"}"/>'
    fx = sx + sw_ - M_ - 26
    p5 = seg(v, T_CINCO + 0.2, 0.4)
    s += grp(rrect(-15, -9, 30, 18, 9, AMARELO_C, AZUL, 1.6, None) + text(0, 3.4, '5 km', 8.6, 800, AZUL, 'middle', -0.02), fx + 13, ry + 4.5,
             lerp(0.8, 1, B(p5)) if p5 > 0 else 0.8)
    s += text(sx + M_, ry + 26, 'Se doer, o treino muda.', 8.2, 600, '#34479A', 'start', -0.01)
    return s


def celular(cx, cy, sc, t, v):
    if sc <= 0.001: return ''
    W_, H_ = 222, 236
    x0, y0 = -W_ / 2, -H_ / 2
    BZ = 4.5
    s = rrect(x0, y0, W_, H_, 28, '#10183A', NOITE, 2, (5, 6))
    sx, sy, sw_, sh_ = x0 + BZ, y0 + BZ, W_ - 2 * BZ, H_ - 2 * BZ
    s += f'<clipPath id="cel"><rect x="{sx}" y="{sy}" width="{sw_}" height="{sh_}" rx="24"/></clipPath>'
    s += f'<g clip-path="url(#cel)">{tela_plano(sx, sy, sw_, sh_, v, t)}</g>'
    return grp(s, cx, cy, sc)


LOGO_TOP, CEL_Y, CEL_SC, BTN_Y = 94, 362, 1.06, 522


def botao(v, t0):
    """botão de CTA pequeno (texto 14 px, altura 34)."""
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
    # frase 'Correr e ter shape. Dá, sim.' no lugar da tela, antes dela entrar
    a = M['Correr e ter shape']
    po = seg(v, M['Começa no seu ritmo'] - 0.3, 0.3)
    if po < 1:
        g = palavras(180, 320, [('Correr', CREME), ('e', CREME), ('ter', CREME), ('shape.', AMARELO_C)], 26, v, a, 0.2)
        g += tag(180, 368, 'Dá, sim.', seg(v, M['Dá, sim'] - 0.08, 0.4), AMARELO_C, 18, NOITE)
        s += grp(g, 0, -14 * E(po), op=1 - po)
    pcel = seg(v, M['Começa no seu ritmo'] - 0.15, 0.5)
    s += celular(180, CEL_Y, CEL_SC * B(pcel), t, v)
    s += botao(v, M['Correr Sem Doer'] - 0.35)
    return s


FUN = {'s1': cena1, 's2': cena2, 's3': cena3, 's4': cena4, 's5': cena5, 's6': cena6, 'fecho': fecho}


def mini(op=1.0, dy=0.0):
    if op <= 0: return ''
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
    out.append(mini(mop, mdy + DY))
    if prev != kind:
        p = E(seg(v, CENAS[cur][1] - 0.15, 0.6))
        out.append(f'<clipPath id="wp"><circle cx="{WIPE_C[0]}" cy="{WIPE_C[1]}" r="{430 * p:.2f}"/></clipPath>')
        out.append(f'<g clip-path="url(#wp)">{bg(kind)}{mini(mop, mdy + DY)}</g>')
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
