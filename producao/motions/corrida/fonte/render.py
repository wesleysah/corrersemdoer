"""Motion da corrida (refeito): Maratonista, Corredor e Sonhador. Laranja e azul, pista em linha fina.
Cada quadro é função pura do tempo t. Tempos em v = tempo do arquivo da narração (um áudio só, já com CTA)."""
import sys, math, json, random
sys.path.insert(0, '/home/user/cn/tools')
from lib import *
import base as Bs
Bs.ETIQUETA = True  # etiqueta sem valor, só cifrões, um pouco menor
Bs.ETI_LABEL, Bs.ETI_SC, Bs.ETI_W = '$$$', 0.8, 0.72
from base import (card, tag, painel, palco, whip, linha_txt, Passada, corredor, chao_corre,
                  festa_cheinho, CX, CY, CW, CH, PX, PY, PW, PH, WIPE_C)
import pecas as P

OFF = 0.25
VOZ_DUR = 45.79
M = json.load(open('/home/user/cn/aud/marcas.json'))

FECHO = M['CorrerSD'] - 0.3
DUR = OFF + VOZ_DUR + 1.9
CENAS = [('s1', -1.0, M['corredor'] - 0.25, 'Y'), ('s2', M['corredor'] - 0.25, M['Opa'] - 0.25, 'L'),
         ('s3', M['Opa'] - 0.25, M['Sabe'] - 0.25, 'A'), ('s4', M['Sabe'] - 0.25, M['Chegou'] - 0.25, 'L'),
         ('s5', M['Chegou'] - 0.25, M['Corrida'] - 0.25, 'A'), ('s6', M['Corrida'] - 0.25, FECHO, 'L'),
         ('fecho', FECHO, 999, 'A')]
BTN, BTN_TXT = AMARELO_C, NOITE
LINHA = 'rgba(251,248,240,0.55)'
LINHA_Y = 'rgba(37,71,181,0.45)'    # mesma linha sobre o fundo amarelo da largada      # traço fino da pista sobre o fundo


def k(t):
    return t - OFF


def blend(a, b, f):
    return {kk: lerp(a[kk], b[kk], f) for kk in a}


CORRE = dict(k=1, T=0.62, Lland=28, Lpush=40, lift=34, heel=8, vel=300)
ANDA = dict(k=1, T=0.92, Lland=16, Lpush=22, lift=7, heel=4, vel=90)


def parado_pose(v):
    return dict(CORRE, k=0)


def xadrez(x, y0, y1, w=8, sq=8, op=1.0):
    """faixa quadriculada de chegada."""
    s = ''
    n = int((y1 - y0) / sq)
    for i in range(n):
        for j in range(int(w / (sq / 2)) if w > sq / 2 else 1):
            c = CREME if (i + j) % 2 == 0 else NOITE
            s += f'<rect x="{x + j * sq / 2:.2f}" y="{y0 + i * sq:.2f}" width="{sq / 2:.2f}" height="{sq:.2f}" fill="{c}"/>'
    s += f'<rect x="{x:.2f}" y="{y0:.2f}" width="{w:.2f}" height="{n * sq:.2f}" fill="none" stroke="{NOITE}" stroke-width="1.6"/>'
    return f'<g opacity="{op:.3f}">{s}</g>'


def traco(x0, x1, y, p, col=LINHA, sw=2.2):
    if p <= 0: return ''
    xe = lerp(x0, x1, E(p))
    return f'<path d="M {x0:.2f} {y:.2f} L {xe:.2f} {y:.2f}" stroke="{col}" stroke-width="{sw}" stroke-linecap="round"/>'


def confete(cx, cy, p, n=18, r=70, seed=3):
    if p <= 0 or p >= 1: return ''
    rnd = random.Random(seed)
    cols = [AMARELO_C, LARANJA_V, VERDE, CREME, '#8CCBEF']
    s = ''
    for i in range(n):
        a = rnd.uniform(-math.pi, 0) if i % 3 else rnd.uniform(-math.pi * 1.1, 0.1)
        d = r * rnd.uniform(0.5, 1.0) * E(p)
        x = cx + math.cos(a) * d
        y = cy + math.sin(a) * d + 60 * p * p
        rot = rnd.uniform(0, 360) + 400 * p
        op = 1 - seg(p, 0.65, 0.35)
        s += f'<rect x="-3" y="-1.6" width="6" height="3.2" rx="1" fill="{cols[i % 5]}" transform="translate({x:.2f} {y:.2f}) rotate({rot:.1f})" opacity="{op:.3f}"/>'
    return s


def linhas_vel(x, y, p, n=3, col=AZUL, op=0.45):
    """traços de velocidade atrás do corredor."""
    if p <= 0: return ''
    s = ''
    for i in range(n):
        L = (26 + 10 * (i % 2)) * E(p)
        yy = y + i * 16
        xo = x - 8 * i
        s += f'<path d="M {xo - L:.2f} {yy:.2f} L {xo:.2f} {yy:.2f}" stroke="{col}" stroke-width="3" stroke-linecap="round" opacity="{op:.3f}"/>'
    return s


# ------------------------------------------------------------------ cena 1: largada, Maratonista sai e já chegou
GY1 = [296, 380, 464]
X_LARG, X_CHEG = 66, 190
SC1 = 0.22


def _pm(v):
    a = seg(v, M['maratonista'] + 0.05, 0.12)
    b = 1 - seg(v, M['chegou'] + 0.2, 0.6)
    return dict(k=a * b, T=0.36, Lland=34, Lpush=48, lift=52, heel=8, vel=VEL_M)


VEL_M = 300
PM = Passada(-1.5, 9.0, _pm)
PARADO = Passada(-1.5, 50.0, lambda v: dict(CORRE, k=0))


def x_mara(v):
    return X_LARG + PM.dist(v) * SC1


def cena1(t, v):
    s = ''
    # 'Atenção!' sozinho, depois o título
    pa = seg(v, M['Atenção'] - 0.08, 0.35)
    po = seg(v, M['Foi'] - 0.2, 0.2)
    if pa > 0 and po < 1:
        wob = 1 + 0.04 * math.sin((v - 0.1) * 12) * (1 - seg(v, 0.5, 0.3))
        s += grp(text(180, 168, 'Atenção!', 40, 800, AZUL, 'middle', -0.05), 0, 0, B(pa) * wob * lerp(1, 0.7, E(po)),
                 op=1 - po, ox=180, oy=156)
    pt = seg(v, M['corredor'] - 0.75, 0.3)
    s += grp(title(180, 120, [[('Foi', NOITE), ('dada', NOITE)], [('a', NOITE), ('largada!', AZUL)]], 30, v, M['Foi'], 0.16), 0, -10 * E(pt), op=1 - pt)
    # pista em linha fina
    g = ''
    for i, gy in enumerate(GY1):
        g += traco(36, 324, gy, seg(v, 0.15 + i * 0.1, 0.6), LINHA_Y)
    pl = E(seg(v, 0.6, 0.4))
    g += f'<path d="M {X_LARG + 10} {GY1[0] - 50} L {X_LARG + 10} {GY1[-1] + 6}" stroke="{AZUL}" stroke-width="2" stroke-dasharray="4 5" opacity="{0.45 * pl:.3f}"/>'
    g += xadrez(X_CHEG + 14, GY1[0] - 52, GY1[-1] + 6, 8, 8, pl)
    # largada: 'PÁ!'
    pp = seg(v, M['largada'] - 0.06, 0.25)
    pq = seg(v, M['largada'] + 0.9, 0.3)
    if pp > 0 and pq < 1:
        bx, by = 100, 228
        for i in range(8):
            a = i * math.pi / 4
            r0, r1 = 26 + 6 * E(pp), 34 + 12 * E(pp)
            g += (f'<path d="M {bx + math.cos(a) * r0:.2f} {by + math.sin(a) * r0 * 0.8:.2f} L {bx + math.cos(a) * r1:.2f} {by + math.sin(a) * r1 * 0.8:.2f}" '
                  f'stroke="{VERMELHO}" stroke-width="3" stroke-linecap="round" opacity="{1 - pq:.3f}"/>')
        g += grp(pill(0, 0, 'PÁ!', 16, VERMELHO, BRANCO, 800, 2.5, (3, 4))[0], bx, by, B(pp), op=1 - pq)
    # personagens
    pin = [seg(v, 0.5 + i * 0.12, 0.4) for i in range(3)]
    xm = x_mara(v)
    troca = seg(v, M['Também'] - 0.1, 0.3)
    vm = seg(v, M['maratonista'] + 0.1, 0.25) * (1 - seg(v, M['chegou'] - 0.1, 0.4))
    if vm > 0:
        g += linhas_vel(xm - 24, GY1[0] - 52, vm, 3, AZUL, 0.55)
    if troca < 1:
        g += grp(corredor(PM, v, xm, GY1[0], SC1, mara=True, camisa=VERDE, cara='firme'), 0, 0, B(pin[0]) * (1 - troca), ox=xm, oy=GY1[0])
    if troca > 0:
        g += grp(art('verde', xm - 29, GY1[0] - 73, 58, 73, t), 0, 0, B(troca), ox=xm, oy=GY1[0])
    hop = -3 * abs(math.sin(v * 7)) * seg(v, M['largada'], 0.3)
    g += grp(corredor(PARADO, v, X_LARG, GY1[1] + hop, SC1, cara='firme'), 0, 0, B(pin[1]), ox=X_LARG, oy=GY1[1])
    g += grp(corredor(PARADO, v, X_LARG, GY1[2], SC1, gordo=True, cara='feliz'), 0, 0, B(pin[2]), ox=X_LARG, oy=GY1[2])
    # 1º lugar
    p1 = seg(v, M['chegou'] + 0.1, 0.4)
    g += tag(xm + 36, GY1[0] - 58, '1º', p1, AZUL, 13, BRANCO)
    s += g
    s += words_line(180, 508, [('Anos', NOITE), ('de', NOITE), ('treino.', AZUL)], 20, 800, -0.045,
                    [seg(v, M['anos'] - 0.1, .3), seg(v, M['anos'] + 0.15, .3), seg(v, M['treino'] - 0.05, .3)])
    s += tag(180, 544, 'Normal.', seg(v, M['Normal'] - 0.05, 0.4), BRANCO, 14, AZUL)
    return s


# ------------------------------------------------------------------ cena 2: o corredor vem com tudo / o sonhador andou 2 cm
GY2 = 428
SC2 = 0.5
TROCA2 = M['sonhador'] - 0.2


def _pc2(v):
    f = seg(v, M['tudo'] - 0.2, 0.6)
    return dict(k=1, T=lerp(0.5, 0.36, f), Lland=lerp(30, 38, f), Lpush=lerp(44, 54, f), lift=lerp(40, 56, f), heel=8, vel=lerp(380, 620, f))


PC2 = Passada(M['corredor'] - 1.5, TROCA2 + 1.0, _pc2)


def _ps2(v):
    a = seg(v, M['andou'] - 0.1, 0.15) * (1 - seg(v, M['andou'] + 0.85, 0.2))
    return dict(ANDA, k=a, vel=40)


PS2 = Passada(TROCA2 - 1, M['Opa'] + 1, _ps2)


def cena2(t, v):
    s = rrect(CX, CY, CW, CH, 22, BRANCO, NOITE, 3, (6, 7))
    tr = seg(v, TROCA2, 0.45)
    # título do cartão troca de 'O corredor' para 'O sonhador'
    if tr < 1:
        s += text(180, CY + 36 - 10 * E(tr), 'O corredor', 21, 800, AZUL, 'middle', -0.04, op=1 - E(tr))
    if tr > 0:
        s += text(180, CY + 36 + 10 * (1 - E(tr)), 'O sonhador', 21, 800, AZUL, 'middle', -0.04, op=E(tr))
    dx = -PW * IO(tr)
    inner = ''
    if tr < 1:
        a = ''
        a += chao_corre(PX - 40, PX + PW + 40, GY2, PC2.dist(v) * SC2, col=AZUL)
        cara = 'cansado' if v > M['demais'] + 0.3 else 'firme'
        suor = seg(v, M['demais'], 0.6)
        a += linhas_vel(126, 318, seg(v, M['tudo'] - 0.1, 0.35))
        a += corredor(PC2, v, 186, GY2, SC2, cara=cara, suor=suor)
        inner += grp(a, dx, 0)
    if tr > 0:
        b = ''
        x0 = 156
        b += f'<path d="M {PX} {GY2 - 14} L {PX + PW} {GY2 - 14}" stroke="{AZUL}" stroke-width="2" opacity=".35"/>'
        xs = x0 + PS2.dist(v) * 0.46
        b += corredor(PS2, v, xs, GY2 - 14, 0.46, gordo=True, cara='feliz')
        # régua: 2 cm
        pr = seg(v, M['centímetros'] - 0.3, 0.4)
        if pr > 0:
            ry = GY2 - 2
            r = f'<path d="M {PX + 20} {ry} L {PX + PW - 20} {ry}" stroke="{AZUL}" stroke-width="2"/>'
            xx = PX + 20
            i = 0
            while xx <= PX + PW - 20:
                hh = 7 if i % 5 == 0 else 4
                r += f'<path d="M {xx:.2f} {ry} L {xx:.2f} {ry - hh}" stroke="{AZUL}" stroke-width="1.6"/>'
                xx += 6; i += 1
            a0, a1 = x0 - 2, xs + 6
            r += f'<rect x="{a0:.2f}" y="{ry - 9}" width="{max(2, a1 - a0):.2f}" height="9" fill="{LARANJA_V}" opacity=".85"/>'
            s_ = grp(r, 0, 0, op=E(pr))
            b += s_
            b += grp(text((a0 + a1) / 2, ry + 15, '2 cm', 11, 800, LARANJA, 'middle', -0.02), 0, 0, op=E(seg(v, M['centímetros'], 0.3)))
        pd = seg(v, M['Dois'] - 0.08, 0.3)
        if pd > 0:
            wob = 1 + 0.06 * math.sin((v - M['Dois']) * 14) * (1 - seg(v, M['Dois'] + 0.5, 0.4))
            b += grp(pill(0, 0, 'Dois!', 20, AMARELO_C, NOITE, 800, 2.5, (3, 4))[0], 244, 330, B(pd) * wob, rot=-6)
        b += confete(xs + 4, GY2 - 160, seg(v, M['emoção'] - 0.05, 1.2), 16, 60, 7)
        inner += grp(b, dx + PW, 0)
    s += painel(PX, PY, PW, PH, inner)
    # linhas de apoio
    if tr < 1:
        s += grp(linha_txt(CY + CH - 37, 'Rápido…', v, M['Rápido'] - 0.1)
                 + linha_txt(CY + CH - 16, 'rápido demais.', v, M['rápido2'] - 0.05, 15, LARANJA), 0, 0, op=1 - E(tr))
    if tr > 0:
        s += grp(linha_txt(CY + CH - 37, 'Andou 2 centímetros.', v, M['andou'] - 0.1)
                 + linha_txt(CY + CH - 16, 'Que emoção!', v, M['emoção'] - 0.05, 15, LARANJA), 0, 0, op=E(tr))
    return s


# ------------------------------------------------------------------ cena 3: metade da pista, o corredor parou
GY3 = 420
SC3 = 0.42
X_PARA = 150


def _pc3(v):
    f = seg(v, M['metade'], 1.6)
    k_ = 1 - seg(v, M['parou'] - 0.35, 0.35)
    return dict(k=k_, T=lerp(0.4, 0.7, f), Lland=lerp(36, 22, f), Lpush=lerp(52, 30, f), lift=lerp(50, 22, f), heel=8, vel=lerp(520, 180, f))


PC3 = Passada(M['Opa'] - 1.0, M['Sabe'] + 1, _pc3)
_D3 = PC3.dist(M['parou'] + 0.2)


def cena3(t, v):
    s = ''
    s += title(180, 200, [[('Metade', AMARELO_C), ('da', CREME), ('pista', CREME)]], 28, v, M['metade'] - 0.1, 0.13)
    g = traco(30, 330, GY3, seg(v, M['Opa'] - 0.3, 0.5))
    g += xadrez(312, GY3 - 46, GY3 + 2, 8, 8, E(seg(v, M['Opa'], 0.4)))
    # bandeira do meio
    pb = seg(v, M['metade'] - 0.1, 0.4)
    if pb > 0:
        bx = 204
        f = (f'<path d="M {bx} {GY3} L {bx} {GY3 - 70}" stroke="{CREME}" stroke-width="2.6" stroke-linecap="round"/>'
             f'<path d="M {bx} {GY3 - 70} L {bx + 30} {GY3 - 63} L {bx} {GY3 - 56} Z" fill="{AMARELO_C}" stroke="{NOITE}" stroke-width="2.2" stroke-linejoin="round"/>')
        g += grp(f, 0, 0, B(pb), ox=bx, oy=GY3)
    # corredor chega correndo e para
    xr = X_PARA - (_D3 - PC3.dist(v)) * SC3
    pa = seg(v, M['parou'] - 0.05, 0.4)
    if v < M['parou']:
        g += corredor(PC3, v, xr, GY3, SC3, cara='firme', suor=seg(v, M['pista'], 0.8))
    else:
        cansa = E(pa)
        g += f'<g transform="translate({X_PARA:.2f} {GY3}) scale({SC3})">{P.parado(v, "cansado", False, 0.85 * cansa, 0.0, ofego=cansa, outra="joelho")}</g>'
        # baforadas de ar e gota de suor
        ph = ((v - M['parou']) / 1.1) % 1
        g += P.ar(X_PARA + 34, GY3 - 100, ph, 1.0)
        gp = ((v - M['parou']) / 1.4) % 1
        g += P.gota(X_PARA + 24, GY3 - 124 + 22 * gp, 0.9, 1 - gp)
    s += g
    # 'Sem fôlego' some quando o carimbo entra
    pc = seg(v, M['Clássico'] - 0.05, 0.25)
    s += tag(X_PARA + 6, 268, 'Sem fôlego', seg(v, M['parou'] + 0.2, 0.4) * (1 - pc), BRANCO, 13, AZUL)
    s += P.carimbo(180, 270, 'CLÁSSICO', pc, -6, 22)
    s += words_line(180, 478, [('Acelerou', CREME), ('no', CREME), ('começo,', AMARELO_C)], 18, 800, -0.04,
                    [seg(v, M['Acelerou'] - 0.1, .3), seg(v, M['começo'] - 0.25, .3), seg(v, M['começo'] - 0.05, .3)])
    s += words_line(180, 504, [('cansou', CREME), ('no', CREME), ('meio.', AMARELO_C)], 18, 800, -0.04,
                    [seg(v, M['cansou'] - 0.1, .3), seg(v, M['meio'] - 0.25, .3), seg(v, M['meio'] - 0.05, .3)])
    return s


# ------------------------------------------------------------------ cena 4: quem não parou? o sonhador, no ritmo dele
GY4 = 436
SC4 = 0.34
X_CORR4 = 178
RUN = [(M['sonhador2'] - 0.4, M['caminhando'] - 0.1), (M['Passou'] - 0.3, M['Inacreditável'] + 0.2)]


def _modo4(v):
    """1 = correndo, 0 = caminhando (transição suave)."""
    f = 0.0
    for a, b in RUN:
        f = max(f, seg(v, a, 0.3) * (1 - seg(v, b, 0.3)))
    return f


def _ps4(v):
    f = _modo4(v)
    vr = lerp(42, 205, seg(v, M['Passou'] - 0.6, 0.5))
    P_ = blend(dict(ANDA, vel=17), dict(CORRE, T=0.6, vel=vr), f)
    P_['k'] = seg(v, M['Sabe'] + 0.2, 0.3) * (1 - seg(v, M['Chegou'] - 0.6, 0.4))
    return P_


PS4 = Passada(M['Sabe'] - 0.5, M['Chegou'] + 0.5, _ps4)


def x_sonh4(v):
    return 86 + PS4.dist(v) * SC4


def cena4(t, v):
    s = card(CX, CY, CW, CH, 'Quem não parou?')
    inner = f'<path d="M {PX} {GY4} L {PX + PW} {GY4}" stroke="{AZUL}" stroke-width="2" opacity=".35"/>'
    inner += xadrez(PX + PW - 16, GY4 - 40, GY4, 8, 8, 0.9)
    # corredor parado, cansado
    inner += f'<g transform="translate({X_CORR4} {GY4}) scale({SC4})">{P.parado(v, "cansado", False, 0.85, 0.0, ofego=1.0, outra="joelho")}</g>'
    ph = ((v - 23) / 1.1) % 1
    inner += P.ar(X_CORR4 + 20, GY4 - 86, ph, 0.7)
    # sonhador, um minuto correndo e dois caminhando
    xs = x_sonh4(v)
    passou = v > M['Passou'] - 0.1
    inner += corredor(PS4, v, xs, GY4, SC4, gordo=True, cara='feliz')
    if passou:
        inner += linhas_vel(xs - 28, GY4 - 80, seg(v, M['Passou'] - 0.1, 0.3) * (1 - seg(v, M['Inacreditável'], 0.5)), 3, AZUL, 0.4)
    # tag no alto do painel
    pr = seg(v, M['ritmo'] - 0.2, 0.4)
    pi = seg(v, M['Inacreditável'] - 0.1, 0.4)
    inner += tag(128, PY + 22, 'No ritmo dele', pr * (1 - seg(v, M['Inacreditável'] - 0.3, 0.2)), AMARELO_C, 13, NOITE)
    inner += tag(128, PY + 22, 'Inacreditável!', pi, AMARELO_C, 14, NOITE, 1 + 0.03 * math.sin(v * 9))
    inner += confete(xs, GY4 - 96, seg(v, M['Inacreditável'] - 0.05, 1.2), 14, 56, 11)
    s += painel(PX, PY, PW, PH, inner)
    # 1 min correndo / 2 min caminhando: acende o que ele está fazendo
    f = _modo4(v)
    for j, (lab, mk, on) in enumerate((('1 min correndo', 'minuto', f), ('2 min caminhando', 'caminhando', 1 - f))):
        p = seg(v, M[mk] - 0.15, 0.4)
        if p <= 0: continue
        yy = CY + CH - 37 + j * 22
        w_ = tw(lab, 14, 800, -0.02)
        x0 = 180 - (w_ + 18) / 2
        col = LARANJA if on > 0.5 else AZUL
        r = f'<circle cx="{x0 + 5}" cy="{yy - 5}" r="5" fill="{LARANJA_V if on > 0.5 else BRANCO}" stroke="{AZUL}" stroke-width="2"/>'
        r += text(x0 + 18, yy, lab, 14, 800, col, 'start', -0.02)
        s += grp(r, 0, 8 * (1 - E(p)), op=cl(p * 1.6) * lerp(0.55, 1.0, on))
    return s


# ------------------------------------------------------------------ cena 5: chegou! segundo lugar e feliz da vida
PAL_Y, PAL_R = 382, 74


def cena5(t, v):
    s = ''
    ch = M['Chegou']
    pc = seg(v, ch - 0.08, 0.35)
    wob = 1 + 0.05 * math.sin((v - ch) * 12) * (1 - seg(v, ch + 0.5, 0.4))
    s += grp(text(180, 226, 'Chegou!', 38, 800, AMARELO_C, 'middle', -0.05), 0, 0, B(pc) * wob, ox=180, oy=214)
    s += palco(180, PAL_Y, PAL_R, B(seg(v, ch - 0.35, 0.45)))
    # fita de chegada que arrebenta
    pf = seg(v, ch - 0.25, 0.3)
    br = seg(v, ch + 0.05, 0.45)
    if pf > 0:
        fy = PAL_Y - 40
        if br <= 0:
            s += f'<path d="M 60 {fy} L 300 {fy}" stroke="{VERMELHO}" stroke-width="4" stroke-linecap="round" opacity="{E(pf):.3f}"/>'
        elif br < 1:
            d = 120 * E(br)
            op = 1 - seg(br, 0.5, 0.5)
            s += (f'<path d="M 60 {fy} Q {120 - d * 0.2:.2f} {fy + 30 * br:.2f} {170 - d:.2f} {fy + 50 * br:.2f}" stroke="{VERMELHO}" stroke-width="4" fill="none" stroke-linecap="round" opacity="{op:.3f}"/>'
                  f'<path d="M 300 {fy} Q {240 + d * 0.2:.2f} {fy + 30 * br:.2f} {190 + d:.2f} {fy + 50 * br:.2f}" stroke="{VERMELHO}" stroke-width="4" fill="none" stroke-linecap="round" opacity="{op:.3f}"/>')
    pin = seg(v, ch - 0.2, 0.45)
    s += grp(festa_cheinho(t, v), 180 - 62, PAL_Y - 116 + 18 * (1 - E(pin)), op=cl(pin * 2))
    s += confete(180, PAL_Y - 90, seg(v, ch + 0.05, 1.6), 24, 110, 5)
    # medalha de 2º
    pm = seg(v, M['Segundo'] - 0.1, 0.45)
    if pm > 0:
        md = (f'<path d="M -8 -30 L -3 -8 M 8 -30 L 3 -8" stroke="{AZUL}" stroke-width="4" stroke-linecap="round"/>'
              f'<circle cx="2" cy="6" r="17" fill="{NOITE}"/><circle cx="0" cy="4" r="17" fill="{AMARELO_C}" stroke="{NOITE}" stroke-width="2.6"/>'
              + text(0, 9.5, '2º', 15, 800, NOITE, 'middle', -0.02))
        s += grp(md, 262, PAL_Y - 128, B(pm), rot=8 * math.sin(v * 3))
    s += words_line(180, 494, [('Segundo', CREME), ('lugar', CREME)], 20, 800, -0.045,
                    [seg(v, M['Segundo'] - 0.1, .3), seg(v, M['Segundo'] + 0.2, .3)])
    s += words_line(180, 522, [('e', CREME), ('feliz', AMARELO_C), ('da', CREME), ('vida.', CREME)], 20, 800, -0.045,
                    [seg(v, M['feliz'] - 0.3, .3), seg(v, M['feliz'] - 0.1, .3), seg(v, M['feliz'] + 0.15, .3), seg(v, M['feliz'] + 0.3, .3)])
    return s


# ------------------------------------------------------------------ cena 6: a moral
G6 = 476
FEET = 32  # a arte 'festa' tem os pés abaixo da caixa de 140


def cena6(t, v):
    s = ''
    g2 = M['Ganha'] - 0.15
    po = seg(v, g2 - 0.3, 0.3)
    if po < 1:
        t1 = title(180, 196, [[('Corrida', CREME), ('de', CREME), ('verdade', CREME)], [('não', CREME), ('é', CREME), ('contra', CREME)],
                              [('ninguém.', AMARELO_C)]], 26, v, M['Corrida'] - 0.1, 0.17)
        s += grp(t1, 0, -14 * E(po), op=1 - po)
    if v > g2 - 0.05:
        s += title(180, 196, [[('Ganha', CREME), ('quem', CREME)], [('tem', CREME), ('plano', AMARELO_C)],
                              [('e', CREME), ('não', CREME), ('desiste.', AMARELO_C)]], 26, v, g2, 0.17)
    # os três na mesma linha; no 'Ganha quem tem plano' o sonhador ganha destaque
    foco = E(seg(v, M['plano'] - 0.3, 0.5))
    pl = seg(v, M['Corrida'] + 0.3, 0.5)
    g = traco(56, 304, G6, pl)
    pin = [seg(v, M['Corrida'] + 0.4 + i * 0.15, 0.45) for i in range(3)]
    dim = lerp(1, 0.45, foco)
    g += grp(art('verde', 66, G6 - 92, 64, 92, t), 0, 0, B(pin[0]), op=dim, ox=98, oy=G6)
    g += grp(f'<g transform="translate(180 {G6}) scale(0.33)">{P.parado(v, "feliz", False, 0.0, 0.0, outra="solta")}</g>', 0, 0, B(pin[1]), op=dim, ox=180, oy=G6)
    sc_ = lerp(0.72, 0.86, foco)
    if foco > 0:
        g += f'<circle cx="264" cy="{G6 - 48}" r="{56 * foco:.2f}" fill="{CREME}" opacity="{0.16 * foco:.3f}"/>'
    g += grp(festa_cheinho(t, v), 264 - 62 * sc_, G6 - 140 * sc_ - FEET * sc_, sc_ * B(pin[2]), ox=62 * sc_, oy=140 * sc_)
    s += g
    return s


# ------------------------------------------------------------------ fecho: tela 'Seu plano está pronto' do app + CTA
def tela_plano(sx, sy, sw_, sh_, v, t):
    M_ = 14
    s = f'<rect x="{sx}" y="{sy}" width="{sw_}" height="{sh_}" fill="{CREME}"/>'
    ew = tw('SEU PLANO ESTÁ PRONTO', 6.6, 800, 0.12) + 14
    s += f'<rect x="{sx + M_}" y="{sy + 16}" width="{ew:.2f}" height="12.5" rx="6.25" fill="{AZUL}"/>'
    s += text(sx + M_ + 7, sy + 24.6, 'SEU PLANO ESTÁ PRONTO', 6.6, 800, CREME, 'start', 0.12)
    s += text(sx + M_, sy + 48, 'Você começa na', 13.5, 800, AZUL, 'start', -0.03)
    s += text(sx + M_, sy + 64, 'semana 1 de 14.', 13.5, 800, AZUL, 'start', -0.03)
    s += text(sx + M_, sy + 80, 'Subida devagar, sem paredão.', 8.2, 600, '#34479A', 'start', -0.01)
    # cartão do primeiro treino
    cy0 = sy + 92
    pz = seg(v, M['zero'] - 0.15, 0.4)
    c = rrect(sx + M_, cy0, sw_ - 2 * M_, 56, 12, BRANCO, AZUL, 2, (3, 3))
    c += text(sx + M_ + 10, cy0 + 15, 'Primeiro treino', 8.2, 600, '#34479A', 'start', -0.01)
    if pz > 0:
        c += f'<rect x="{sx + M_ + 6}" y="{cy0 + 20}" width="{(sw_ - 2 * M_ - 12) * E(pz):.2f}" height="30" rx="7" fill="{AMARELO_C}" opacity=".9"/>'
    c += text(sx + M_ + 10, cy0 + 32, '6× 1 min correndo', 10, 800, AZUL, 'start', -0.02)
    c += text(sx + M_ + 10, cy0 + 45, '+ 2 min caminhando', 10, 800, AZUL, 'start', -0.02)
    s += c
    # semanas até os 5 km
    ry = sy + 172
    n, g = 14, 2.5
    bw = (sw_ - 2 * M_ - 34 - (n - 1) * g) / n
    pc = E(seg(v, M['cinco'] - 0.5, 0.9))
    s += text(sx + M_, ry - 6, 'Semana 1', 7.6, 800, AZUL, 'start', -0.01)
    for i in range(n):
        on = i == 0 or (i + 0.5) / n <= pc
        s += f'<rect x="{sx + M_ + i * (bw + g):.2f}" y="{ry}" width="{bw:.2f}" height="9" rx="3" fill="{LARANJA if on else "#D3D9EE"}"/>'
    fx = sx + sw_ - M_ - 26
    p5 = seg(v, M['cinco'] + 0.2, 0.4)
    k5 = grp(rrect(-15, -9, 30, 18, 9, AMARELO_C, AZUL, 1.6, None) + text(0, 3.4, '5 km', 8.6, 800, AZUL, 'middle', -0.02), fx + 13, ry + 4.5,
             lerp(0.8, 1, B(p5)) if p5 > 0 else 0.8)
    s += k5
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


# fecho mais compacto: quadro menor e botão mais alto, com respiro igual acima e abaixo
CEL_Y, CEL_SC, BTN_Y = 364, 1.08, 538


def fecho(t, v):
    s = logo(180, 92, 34, t=v, t0=FECHO + 0.05)
    pcel = seg(v, M['CorrerSD'] - 0.1, 0.5)
    s += celular(180, CEL_Y, CEL_SC * B(pcel), t, v)
    lw = tw('Começar hoje', 20, 800, -0.02)
    aw = 18
    bw_ = lw + 10 + aw + 60
    bt = rrect(-bw_ / 2, -25, bw_, 50, 25, BTN, NOITE, 3, (5, 6))
    x0 = -bw_ / 2 + 30
    bt += text(x0, 7.2, 'Começar hoje', 20, 800, BTN_TXT, 'start', -0.02)
    ax_ = x0 + lw + 10
    bt += (f'<path d="M {ax_:.2f} 0 L {ax_ + aw:.2f} 0 M {ax_ + aw - 6:.2f} -6 L {ax_ + aw:.2f} 0 L {ax_ + aw - 6:.2f} 6" '
           f'fill="none" stroke="{BTN_TXT}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>')
    tb = M['Começar'] - 0.15
    pb = seg(v, tb, 0.5)
    pulse = 1 + 0.035 * max(0, math.sin((v - tb - 0.6) * 4.2)) if v > tb + 0.6 else 1
    s += grp(bt, 180, BTN_Y, B(pb) * pulse)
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
