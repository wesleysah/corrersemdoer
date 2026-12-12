"""Motion da canelite: 'O tênis de R$ 899 não corre por você'. Laranja e azul.
Cada quadro é função pura do tempo t. Tempos em v = tempo do arquivo da narração (um áudio só, já com CTA)."""
import sys, math, json
sys.path.insert(0, '/home/user/cn/tools')
from lib import *
import base as Bs
from base import (card, tag, painel, whip, linha_txt, balao_fala, Passada, corredor, chao_corre,
                  tenis_icone, CX, CY, CW, CH, PX, PY, PW, PH, WIPE_C)
import pecas as P
import canela as C

OFF = 0.25
VOZ_DUR = 65.52
M = json.load(open('/home/user/cn/aud/marcas.json'))

FECHO = M['app'] - 0.35
DUR = OFF + VOZ_DUR + 1.8
CENAS = [('s1', -1.0, M['sabado'] - 0.25, 'A'), ('s2', M['sabado'] - 0.25, M['famosa'] - 0.25, 'L'),
         ('s3', M['famosa'] - 0.25, M['segredo'] - 0.25, 'A'), ('s4', M['segredo'] - 0.25, M['etenis'] - 0.25, 'L'),
         ('s5', M['etenis'] - 0.25, M['passa'] - 0.25, 'A'), ('s6', M['passa'] - 0.25, FECHO, 'L'),
         ('fecho', FECHO, 999, 'A')]
BTN, BTN_TXT = AMARELO_C, NOITE


def k(t):
    return t - OFF


# ------------------------------------------------------------------ cena 1: tênis novo, etiqueta, corre todo dia
def _p1(v):
    f = seg(v, M['segunda'], M['corre3'] + 1.0 - M['segunda'])
    return dict(k=1, T=lerp(0.66, 0.5, f), Lland=lerp(32, 38, f), Lpush=lerp(46, 52, f), lift=46, heel=8, vel=lerp(300, 420, f))


P1 = Passada(-1.5, 13.5, _p1)
SC1, X1, GY1 = 0.70, 186, 500
DIAS_S1 = [('Seg', 'segunda'), ('Ter', 'terca'), ('Qua', 'quarta'), ('Qui', 'quinta'), ('Sex', 'sexta'), ('Sáb', None), ('Dom', None)]


def cena1(t, v):
    s = ''
    ag = M['agora']
    pout = seg(v, ag - 0.2, 0.2)
    if pout < 1:
        l1 = words_line(180, 128, [('Tênis', CREME), ('novo', CREME)], 30, 800, -0.045,
                        [seg(v, M['tenis'] - 0.1, .3), seg(v, M['tenis'] + 0.25, .3)])
        l2 = words_line(180, 166, [('de', CREME), ('R$', AMARELO_C), ('899', AMARELO_C)], 30, 800, -0.045,
                        [seg(v, 0.6, .3), seg(v, 0.85, .3), seg(v, 1.1, .3)])
        s += grp(l1 + l2, 0, -20 * E(pout), op=1 - pout)
    if v > ag - 0.25:
        pa = seg(v, ag - 0.1, 0.4)
        wob = 1 + 0.04 * math.sin((v - ag) * 9) * (1 - seg(v, ag + 1.2, 0.6))
        s += grp(text(180, 150, 'Agora vai!', 40, 800, AMARELO_C, 'middle', -0.05), 0, 0, B(pa) * wob, rot=-4 * (1 - E(pa)), ox=180, oy=138)
    # chão e corredor
    pin = seg(v, -0.2, 0.45)
    cara = 'cansado' if v > M['corre3'] else 'feliz'
    suor = seg(v, M['quarta'], 2.2)
    g = chao_corre(30, 330, GY1, P1.dist(v) * SC1)
    g += corredor(P1, v, X1, GY1, SC1, gordo=True, cara=cara, suor=suor)
    s += grp(g, 0, 0, B(pin), ox=X1, oy=GY1)
    # semana: os dias acendendo
    pw = seg(v, M['segunda'] - 0.4, 0.4)
    if pw > 0:
        w_, gap = 38, 5
        x0 = 180 - (7 * w_ + 6 * gap) / 2
        row = ''
        for i, (lab, mk) in enumerate(DIAS_S1):
            x = x0 + i * (w_ + gap)
            on = mk is not None and v >= M[mk] - 0.05
            pon = seg(v, M[mk] - 0.05, 0.25) if mk else 0
            fill = LARANJA_V if on else BRANCO
            col = CREME if on else AZUL
            b = rrect(x, 0, w_, 44, 12, fill, NOITE, 2.5, (3, 4))
            b += text(x + w_ / 2, 17, lab, 11.5, 800, col, 'middle', -0.02)
            if on:
                b += grp(f'<path d="M -6 0 L -2 4 L 6 -5" fill="none" stroke="{CREME}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>',
                         x + w_ / 2, 31, B(seg(v, M[mk] + 0.1, 0.3)))
            row += grp(b, 0, -6 * math.sin(math.pi * pon) if 0 < pon < 1 else 0)
        s += grp(row, 0, 530 + 16 * (1 - E(pw)), op=cl(pw * 2))
    return s


# ------------------------------------------------------------------ cena 2: sábado, dor na canela, Joelho de muleta
LAND_Y = 432
CH_X, CH_SC = 96, 0.56


def cena2(t, v):
    s = ''
    ps = seg(v, M['sabado'] - 0.05, 0.4)
    s += tag(180, 200, 'Sábado', ps, AMARELO_C, 16, NOITE)
    # chão: patamar + escada descendo para a direita
    a = f'<rect x="-10" y="{LAND_Y}" width="172" height="200" fill="#C93D0E"/>'
    a += f'<path d="M -10 {LAND_Y} L 162 {LAND_Y}" stroke="{NOITE}" stroke-width="2.6"/>'
    a += C.escada(162, LAND_Y, 3, 44, 24, '#C93D0E', 200)
    a += f'<rect x="294" y="{LAND_Y + 72}" width="80" height="200" fill="#C93D0E"/><path d="M 294 {LAND_Y + 72} L 372 {LAND_Y + 72}" stroke="{NOITE}" stroke-width="2.6"/>'
    s += grp(a, 0, 30 * (1 - E(seg(v, M['sabado'] - 0.3, 0.5))))
    dor = M['dor']
    p = E(seg(v, dor - 0.1, 0.35))
    trem = seg(v, M['escada'], 0.3) * (1 - 0.6 * seg(v, M['joelho'], 1.0))
    cara = 'feliz' if v < dor - 0.1 else 'dor'
    g, cn = C.cheinho_canela(v, lev=p, curva=p * 0.9, mao=p, cara=cara, tremor=trem, pulo=p)
    # tenta descer a escada: inclina pra frente e volta
    lean = 0
    if v > M['escada']:
        q = seg(v, M['escada'], 1.0)
        lean = 10 * math.sin(math.pi * q)
    s += f'<g transform="translate({CH_X + lean:.2f} {LAND_Y}) scale({CH_SC})">{g}</g>'
    if v > dor - 0.05:
        s += P.pontada_fx(CH_X + lean + cn[0] * CH_SC, LAND_Y + cn[1] * CH_SC, seg(v, dor - 0.05, 0.25), v, 15)
        s += tag(116, 244, 'AI!', seg(v, dor, 0.3), VERMELHO, 18, BRANCO, 1 + 0.05 * math.sin(v * 16))
        fl = 1 - seg(v, dor - 0.05, 0.22)
        if fl > 0:
            s += f'<rect x="0" y="0" width="{W}" height="{H}" fill="{BRANCO}" opacity="{0.35 * fl:.3f}"/>'
    s += tag(180, 584, 'Dor ao longo da canela', seg(v, M['canela1'] - 0.3, 0.4), BRANCO, 14, AZUL)
    # Joelho de muleta entra pela direita, em pé no chão de baixo
    pj = seg(v, M['joelho'] - 0.35, 0.55)
    if pj > 0:
        jx = lerp(380, 228, E(pj))
        hop = -5 * abs(math.sin(v * 6)) * (1 - seg(v, M['joelho'] + 0.6, 0.3))
        s += C.joelho_muleta(jx, LAND_Y + 72 - 126 + hop, 104, 126, t)
    pb = seg(v, M['naofui'] - 0.25, 0.4)
    if pb > 0:
        inner = (text(262, 284, 'Dessa vez', 15, 800, AZUL, 'middle', -0.03)
                 + text(262, 304, 'não fui eu.', 15, 800, LARANJA, 'middle', -0.03))
        s += balao_fala(192, 256, 140, 62, (260, 372), inner, B(pb))
    return s


# ------------------------------------------------------------------ cena 3: canelite (o que é, em quem aparece, por quê)
def seta_sobe(cx, cy, v):
    s = (f'<path d="M {cx - 18} {cy + 10} L {cx - 6} {cy + 8} L {cx + 2} {cy + 4} L {cx + 16} {cy - 12}" fill="none" stroke="{LARANJA}" '
         f'stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>'
         f'<path d="M {cx + 6} {cy - 13} L {cx + 17} {cy - 13} L {cx + 17} {cy - 2}" fill="none" stroke="{LARANJA}" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>')
    return s


def cena3(t, v):
    s = card(CX, CY, CW, CH, 'Canelite')
    s += tag(180, 276, 'dor ao longo da canela', seg(v, M['canelite'] + 0.2, 0.45), AMARELO_C, 13, NOITE)
    s += text(180, 314, 'Muito comum em quem:', 13, 600, AZUL, 'middle', -0.02, op=E(seg(v, M['comum'] - 0.3, 0.4)))
    rows = [('comecando', 'Está começando'), ('aumenta', 'Aumenta de repente')]
    for i, (mk, lab) in enumerate(rows):
        yc = 344 + i * 48
        p = seg(v, M[mk] - 0.15, 0.45)
        if p <= 0: continue
        r = rrect(66, yc - 19, 228, 38, 12, BOX_AM, NOITE, 2.5, (3, 4))
        r += tenis_icone(92, yc - 1, 0.58) if mk == 'comecando' else seta_sobe(92, yc, v)
        r += text(124, yc + 5, lab, 14, 800, AZUL, 'start', -0.03)
        s += grp(r, 0, 10 * (1 - E(p)), op=cl(p * 1.6))
    # impacto x preparo
    po = seg(v, M['osso'] - 0.2, 0.4)
    if po > 0:
        b = f'<path d="M 66 418 L 294 418" stroke="{AZUL}" stroke-width="1.6" opacity=".25"/>'
        fi = E(seg(v, M['impacto'] - 0.1, 0.8))
        fp = E(seg(v, M['prontos'] - 0.1, 0.6))
        for j, (lab, frac, cor, yy) in enumerate((('Impacto', fi, LARANJA_V, 444), ('Preparo', 0.5 * fp, AZUL, 478))):
            b += text(66, yy + 5, lab, 12.5, 800, AZUL, 'start', -0.02)
            b += f'<rect x="138" y="{yy - 8}" width="156" height="16" rx="8" fill="{BOX_AM}" stroke="{NOITE}" stroke-width="2"/>'
            if frac > 0.01:
                b += f'<rect x="138" y="{yy - 8}" width="{156 * frac:.2f}" height="16" rx="8" fill="{cor}" stroke="{NOITE}" stroke-width="2"/>'
        if fi > 0.98:
            pl = 0.5 + 0.5 * math.sin(v * 10)
            b += f'<rect x="136" y="434" width="160" height="20" rx="10" fill="none" stroke="{VERMELHO}" stroke-width="{2 + 1.5 * pl:.2f}" opacity=".8"/>'
        s += grp(b, 0, 0, op=cl(po * 2))
    s += tag(180, 560, 'Impacto demais, cedo demais', seg(v, M['prontos'] + 0.3, 0.45), BRANCO, 14, AZUL)
    return s


# ------------------------------------------------------------------ cena 4: o segredo (3 corridas, folga entre elas, sobe aos poucos)
SEMANA = [('Seg', 1), ('Ter', 0), ('Qua', 1), ('Qui', 0), ('Sex', 1), ('Sáb', 0), ('Dom', 0)]


def _p4(v):
    return dict(k=1, T=0.62, Lland=30, Lpush=44, lift=40, heel=8, vel=300)


P4 = Passada(M['segredo'] - 1, M['etenis'] + 1, _p4)
DEG = [(78, 470), (128, 458), (178, 446), (228, 434)]   # (x esquerdo, topo) de cada degrau; largura 50


def cena4(t, v):
    s = card(CX, CY, CW, CH, 'O segredo')
    w_, gap = 30, 5
    x0 = 180 - (7 * w_ + 6 * gap) / 2
    for i, (lab, corre) in enumerate(SEMANA):
        x = x0 + i * (w_ + gap)
        pd = seg(v, M['tres'] - 0.3 + i * 0.06, 0.35)
        if pd <= 0: continue
        on = corre and v > M['tres'] - 0.1
        b = text(x + w_ / 2, 266, lab, 10.5, 800, AZUL, 'middle', -0.02)
        b += rrect(x, 274, w_, 40, 9, LARANJA_V if on else BOX_AM, NOITE, 2.2, (2, 3))
        if corre:
            b += grp(tenis_icone(0, 0, 0.36), x + w_ / 2 - 1, 294, B(seg(v, M['tres'] + i * 0.08, 0.3)))
        else:
            b += C.zz(x + w_ / 2, 295, 1.0, E(seg(v, M['descanso'] - 0.1 + i * 0.05, 0.35)))
        s += grp(b, 0, 8 * (1 - E(pd)), op=cl(pd * 1.6))
    s += text(180, 340, '3 corridas, com folga entre elas', 13, 600, AZUL, 'middle', -0.02, op=E(seg(v, M['descanso'] + 0.4, 0.4)))
    # escadinha: o treino sobe aos poucos, com o sabichão subindo
    pa = seg(v, M['aos_poucos'] - 0.4, 0.4)
    if pa > 0:
        e = ''
        for i, (x, y) in enumerate(DEG):
            pi_ = E(seg(v, M['aos_poucos'] - 0.3 + i * 0.12, 0.35))
            hh = (484 - y) * pi_
            e += f'<rect x="{x}" y="{484 - hh:.2f}" width="50" height="{hh:.2f}" fill="{BOX_AM}" stroke="{NOITE}" stroke-width="2.2"/>'
            if pi_ > 0.9:
                e += text(x + 25, 481, f'S{i + 1}', 9.5, 800, AZUL, 'middle', 0)
        # sabichão de amarelo trotando em cima dos degraus
        q = cl((v - M['aos_poucos'] - 0.2) / 3.0)
        q = q if v < M['descansotreino'] + 0.5 else 1
        xx = lerp(DEG[0][0] + 22, DEG[-1][0] + 26, q)
        idx = min(3, int((xx - DEG[0][0]) / 50))
        yy = DEG[idx][1]
        e += corredor(P4, v, xx, yy, 0.27, cara='feliz')
        s += grp(e, 0, 0, op=cl(pa * 2))
    s += tag(180, 556, 'O descanso também é treino', seg(v, M['descansotreino'] - 0.1, 0.45), AMARELO_C, 14, NOITE)
    s += text(180, 596, 'É nele que o corpo fica mais forte.', 13, 600, CREME, 'middle', -0.02, op=E(seg(v, M['forte'] - 0.1, 0.4)))
    return s


# ------------------------------------------------------------------ cena 5: e o tênis? ajuda, mas não corre por você
def cena5(t, v):
    s = ''
    s += title(180, 190, [[('E', CREME), ('o', CREME), ('tênis?', AMARELO_C)]], 30, v, M['etenis'] - 0.1, 0.09)
    ac = M['acostuma']
    up = E(seg(v, ac - 0.2, 0.6))
    ps = seg(v, M['etenis'] - 0.1, 0.45)
    ang = -8 + 9 * math.sin(v * 2.6)
    g = C.tenis_grande(0, 0, 3.6, ang, -4 + 3 * math.sin(v * 1.7))
    g += P.carimbo(0, 0, 'NÃO CORRE POR VOCÊ', seg(v, M['porvoce'] - 0.05, 0.22), -9, 17)
    s += grp(g, 196, lerp(318, 296, up), B(ps) * lerp(1, 0.86, up))
    pa = seg(v, M['ajuda'] - 0.1, 0.4)
    pao = seg(v, ac - 0.25, 0.3)
    if pa > 0 and pao < 1:
        pl_, _ = pill(0, 0, 'Ajuda, claro.', 15, BRANCO, AZUL, 800, 2.5, (3, 4), padx=18, h=34)
        pl_ += grp(badge(0, 0, True, 11, 2.6), 72, -16, B(seg(v, M['ajuda'] + 0.3, 0.4)))
        s += grp(pl_, 180, 404, B(pa), op=1 - pao)
    # o cheinho olha a etiqueta e chora
    pc = seg(v, ac - 0.1, 0.5)
    if pc > 0:
        s += tag(180, 404, 'Nem acostuma a canela mais rápido', seg(v, ac + 0.1, 0.4), BRANCO, 13, AZUL)
        g2, _ = C.cheinho_canela(v, lev=0, curva=0.12, mao=0, cara='choro', pulo=0)
        s += f'<g transform="translate(180 {lerp(700, 598, E(pc)):.2f}) scale(0.56)">{g2}</g>'
    return s


# ------------------------------------------------------------------ cena 6: se a dor não passa, médico ou fisio
def cena6(t, v):
    s = ''
    pm = seg(v, M['passa'] - 0.15, 0.45)
    if pm > 0:
        b = rrect(48, 262, 264, 196, 24, BRANCO, NOITE, 3, (6, 7))
        b += (f'<circle cx="180" cy="310" r="24" fill="{VERMELHO}" stroke="{NOITE}" stroke-width="3"/>'
              f'<path d="M 180 297 L 180 323 M 167 310 L 193 310" stroke="{BRANCO}" stroke-width="7" stroke-linecap="round"/>')
        b += text(180, 364, 'A dor não passa', 20, 800, AZUL, 'middle', -0.04)
        b += text(180, 389, 'com descanso?', 20, 800, AZUL, 'middle', -0.04)
        pmed = E(seg(v, M['medico'] - 0.15, 0.4))
        b += text(180, 420, 'Procure um médico', 14.5, 800, LARANJA, 'middle', -0.03, op=pmed)
        b += text(180, 440, 'ou um fisioterapeuta.', 14.5, 800, LARANJA, 'middle', -0.03, op=pmed)
        s += grp(b, 0, 0, B(pm), ox=180, oy=360)
    return s


# ------------------------------------------------------------------ fecho: tela 'Quais 3 dias' do app + CTA
SEL = [(1, 0.0), (3, 0.3), (5, 0.6)]     # Seg, Qua, Sex (índices do app: 0 = Dom)
DIAS_APP = ['Dom', 'Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb']


def tela_dias(sx, sy, sw_, sh_, v, t):
    M_ = 14
    s = f'<rect x="{sx}" y="{sy}" width="{sw_}" height="{sh_}" fill="{CREME}"/>'
    # barra de progresso do cadastro
    n, g = 7, 3
    segw = (sw_ - 2 * M_ - (n - 1) * g) / n
    for i in range(n):
        s += f'<rect x="{sx + M_ + i * (segw + g):.2f}" y="{sy + 16}" width="{segw:.2f}" height="4" rx="2" fill="{LARANJA if i < 5 else "#D3D9EE"}"/>'
    s += text(sx + M_, sy + 42, 'Quais 3 dias você', 13.5, 800, AZUL, 'start', -0.03)
    s += text(sx + M_, sy + 58, 'vai correr?', 13.5, 800, AZUL, 'start', -0.03)
    s += text(sx + M_, sy + 76, 'Deixe um dia de descanso', 8.2, 600, '#34479A', 'start', -0.01)
    s += text(sx + M_, sy + 87, 'entre as corridas.', 8.2, 600, '#34479A', 'start', -0.01)
    bw = (sw_ - 2 * M_ - 6 * 3) / 7
    t0 = M['semana']
    for i, d in enumerate(DIAS_APP):
        on = any(i == j and v >= t0 + dt for j, dt in SEL)
        pk = 0
        for j, dt in SEL:
            if i == j: pk = seg(v, t0 + dt, 0.25)
        x = sx + M_ + i * (bw + 3)
        sc_ = 1 + 0.12 * math.sin(math.pi * pk) if 0 < pk < 1 else 1
        s += grp(C.app_dia(0, 0, bw, d, on), x, sy + 98, sc_, ox=x + bw / 2, oy=sy + 98 + bw * 0.59)
    pc = seg(v, M['lugar'] - 0.15, 0.4)
    if pc > 0:
        cy0 = sy + 140
        c = rrect(sx + M_, cy0, sw_ - 2 * M_, 64, 12, BRANCO, AZUL, 2, (3, 3))
        linhas = [('Corrida:', 'segunda, quarta, sexta'), ('Fortalecimento:', 'terça e quinta'), ('Descanso:', 'os outros dias')]
        for j, (a, b_) in enumerate(linhas):
            yy = cy0 + 18 + j * 16
            hl = j == 2 and v > M['lugar'] + 0.2
            if hl:
                c += f'<rect x="{sx + M_ + 6}" y="{yy - 10}" width="{sw_ - 2 * M_ - 12}" height="14" rx="5" fill="{AMARELO_C}" opacity="{E(seg(v, M["lugar"] + 0.2, 0.3)):.3f}"/>'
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


def fecho(t, v):
    s = logo(180, 92, 34, t=v, t0=FECHO + 0.05)
    pcel = seg(v, M['app'] + 0.2, 0.5)
    s += celular(180, 386, 1.2 * B(pcel), t, v)
    lw = tw('Começar hoje', 20, 800, -0.02)
    aw = 18
    bw_ = lw + 10 + aw + 60
    bt = rrect(-bw_ / 2, -25, bw_, 50, 25, BTN, NOITE, 3, (5, 6))
    x0 = -bw_ / 2 + 30
    bt += text(x0, 7.2, 'Começar hoje', 20, 800, BTN_TXT, 'start', -0.02)
    ax_ = x0 + lw + 10
    bt += (f'<path d="M {ax_:.2f} 0 L {ax_ + aw:.2f} 0 M {ax_ + aw - 6:.2f} -6 L {ax_ + aw:.2f} 0 L {ax_ + aw - 6:.2f} 6" '
           f'fill="none" stroke="{BTN_TXT}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>')
    tb = M['hoje'] - 0.1
    pb = seg(v, tb, 0.5)
    pulse = 1 + 0.035 * max(0, math.sin((v - tb - 0.6) * 4.2)) if v > tb + 0.6 else 1
    s += grp(bt, 180, 576, B(pb) * pulse)
    return s


FUN = {'s1': cena1, 's2': cena2, 's3': cena3, 's4': cena4, 's5': cena5, 's6': cena6, 'fecho': fecho}


def mini(op=1.0, dy=0.0):
    if op <= 0: return ''
    return f'<g opacity="{op:.3f}">{logo(180, 96 + dy, 23, AMARELO_C, sw=2)}</g>'


def mini_state(v):
    pin = seg(v, M['sabado'] - 0.4, 0.45)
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
