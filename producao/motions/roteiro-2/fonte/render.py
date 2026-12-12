"""Motion do roteiro 2: 'Quanto tempo até correr 5K?'. Laranja e azul intercalando (padrão dos primeiros motions).
Cada quadro é função pura do tempo t. Tempos em v = tempo do arquivo da narração (um áudio só, já com CTA)."""
import sys, os, math, json, random
sys.path.insert(0, '/home/user/r2/tools')
os.environ['PAL'] = 'padrao'
import lib
from lib import *
from base import (card, tag, painel, whip, chao_corre, bandeira, tenis_icone, CX, CY, CW, CH, WIPE_C)
import canela as C

OFF = 0.25
VOZ_DUR = 42.19
_W = json.load(open('/home/user/r2/aud/marcas.json'))
M = {
    'quanto': 0.0, 'zero': 1.76, 'correr': 2.32, 'cinco': 2.72, 'parar': 3.92, 'seguindo': 4.8, 'tres': 6.16,
    'ritmo': 7.08, 'primeira': 8.24, 'corre1': 9.44, 'caminha1': 10.52, 'repete': 11.6, 'parece': 13.12,
    'proposito': 14.4, 'sem4': 15.76, 'dois4': 17.2, 'correndo4': 17.84, 'caminhando4': 18.64,
    'sem8': 19.76, 'sete': 21.0, 'correndo8': 21.68, 'doze': 23.04, 'vinte': 23.88, 'semparar': 24.72,
    'sem14': 25.68, 'semana14': 25.92, 'catorze': 26.2, 'os': 27.257, 'cinco2': 27.36, 'km': 27.68,
    'treinos': 28.88, 'descanso': 30.56, 'se': 31.84, 'repetir': 32.4, 'tudobem': 33.52,
    'esse': 34.24, 'semana_a': 35.08, 'app': 36.48, 'aviso': 37.06, 'ouvido': 37.76, 'correr2': 38.64,
    'caminhar': 39.36, 'comeca': 40.2, 'hoje': 40.64,
}
FECHO = M['esse'] + 0.3
DUR = OFF + VOZ_DUR + 1.8
CENAS = [('s1', -1.0, 8.0, 'A'), ('s2', 8.0, 15.5, 'L'), ('s3', 15.5, 19.5, 'A'), ('s4', 19.5, 25.45, 'L'),
         ('s5', 25.45, 28.65, 'A'), ('s6', 28.65, FECHO, 'L'), ('fecho', FECHO, 999, 'A')]
BTN, BTN_TXT = AMARELO_C, NOITE
CAMINHA_FILL = '#DCE6FF'


def k(t):
    return t - OFF


# ------------------------------------------------------------------ peças
def trilha14(x, y, w, n, h=6, gap=3, cor=LARANJA_V, vazio='#D3D9EE'):
    """as 14 semanas do plano: n preenchidas (n pode ser fracionário)."""
    sw_ = (w - 13 * gap) / 14
    s = ''
    for i in range(14):
        xx = x + i * (sw_ + gap)
        s += f'<rect x="{xx:.2f}" y="{y:.2f}" width="{sw_:.2f}" height="{h}" rx="{h / 2}" fill="{vazio}"/>'
        f = cl(n - i)
        if f > 0.01:
            s += f'<rect x="{xx:.2f}" y="{y:.2f}" width="{sw_ * f:.2f}" height="{h}" rx="{h / 2}" fill="{cor}"/>'
    return s


def legenda(cx, y, itens, size=12.5):
    """itens = [(cor, texto, opacidade)]: bolinha + texto, tudo centralizado."""
    gap, r = 18, 5
    ws = [2 * r + 6 + tw(t_, size, 800, -0.02) for _, t_, _ in itens]
    total = sum(ws) + gap * (len(itens) - 1)
    x = cx - total / 2
    s = ''
    for (cor, t_, op), w_ in zip(itens, ws):
        if op > 0:
            s += (f'<g opacity="{op:.3f}"><circle cx="{x + r:.2f}" cy="{y - 4.3:.2f}" r="{r}" fill="{cor}" stroke="{NOITE}" stroke-width="1.6"/>'
                  + text(x + 2 * r + 6, y, t_, size, 800, AZUL, 'start', -0.02) + '</g>')
        x += w_ + gap
    return s


BAR_X, BAR_W, BAR_Y, BAR_H = 66, 228, 424, 26


def barra(wc, ww, playhead=None, rotulo=None):
    """barra de um ciclo do treino: corre (laranja) + caminha (azul claro). wc, ww em px."""
    s = f'<rect x="{BAR_X}" y="{BAR_Y}" width="{BAR_W}" height="{BAR_H}" rx="9" fill="#EEF1FA" stroke="{NOITE}" stroke-width="2.2"/>'
    if wc > 0.5:
        s += f'<rect x="{BAR_X}" y="{BAR_Y}" width="{wc:.2f}" height="{BAR_H}" rx="9" fill="{LARANJA_V}" stroke="{NOITE}" stroke-width="2.2"/>'
    if ww > 0.5:
        s += f'<rect x="{BAR_X + wc:.2f}" y="{BAR_Y}" width="{ww:.2f}" height="{BAR_H}" rx="9" fill="{CAMINHA_FILL}" stroke="{NOITE}" stroke-width="2.2"/>'
    if rotulo:
        txt, op = rotulo
        s += text(BAR_X + BAR_W / 2, BAR_Y + 17.5, txt, 13, 800, BRANCO, 'middle', -0.02, op=op)
    if playhead is not None:
        x = BAR_X + playhead
        s += (f'<path d="M {x:.2f} {BAR_Y - 5} L {x:.2f} {BAR_Y + BAR_H + 5}" stroke="{NOITE}" stroke-width="3" stroke-linecap="round"/>'
              f'<path d="M {x - 6:.2f} {BAR_Y - 11} L {x + 6:.2f} {BAR_Y - 11} L {x:.2f} {BAR_Y - 4} Z" fill="{NOITE}"/>')
    return s


def janela(t, modo, cid='jan', op_lbl=1.0):
    """painel com o corredor do app: modo 'corre' ou 'anda'."""
    fill = BOX_RS if modo == 'corre' else CAMINHA_FILL
    inner = art(modo, 180 - 62, 290, 124, 114, t)
    inner += f'<path d="M 72 404 L 288 404" stroke="{AZUL}" stroke-width="2.4" stroke-linecap="round" opacity=".35"/>'
    lbl, cor = ('Corre!', LARANJA_V) if modo == 'corre' else ('Caminha', AZUL)
    pl, ww = pill(0, 0, lbl, 11, cor, BRANCO, 800, 2, None, padx=10, h=22)
    inner += grp(pl, 72 + ww / 2, 298, op=op_lbl)
    return painel(62, 282, 236, 128, inner, fill, cid=cid)


def semana_card(t, v, titulo, n, wc, ww, leg, linha, modo, playhead=None, rotulo=None, tit_op=1.0, lbl=1.0):
    s = card(CX, CY, CW, CH, '')
    s += text(180, CY + 36, titulo, 21, 800, AZUL, 'middle', -0.04, op=tit_op)
    s += trilha14(66, 260, 228, n)
    s += janela(t, modo, 'jan' + ''.join(ch for ch in titulo if ch.isdigit()), lbl)
    s += barra(wc, ww, playhead, rotulo)
    s += legenda(180, 474, leg)
    if linha:
        txt, op = linha
        s += text(180, 498, txt, 13, 600, AZUL, 'middle', -0.02, op=op)
    return s


def ciclo(v, t0, frac, per=2.6):
    """cabeça de leitura percorrendo a barra em loop; devolve (posição px, modo)."""
    if v < t0: return None, None
    f = ((v - t0) / per) % 1
    return f * BAR_W, ('corre' if f < frac else 'anda')


# ------------------------------------------------------------------ cena 1: quanto tempo até correr 5K?
def cena1(t, v):
    s = ''
    l1 = words_line(180, 156, [('Quanto', CREME), ('tempo', CREME)], 32, 800, -0.045,
                    [seg(v, -0.15, .3), seg(v, 0.2, .3)])
    l2 = words_line(180, 194, [('até', CREME), ('correr', CREME), ('5K?', AMARELO_C)], 32, 800, -0.045,
                    [seg(v, 1.7, .3), seg(v, 2.2, .3), seg(v, 2.65, .3)])
    s += l1 + l2
    # contador zerado
    pc = seg(v, M['zero'] - 0.2, 0.45)
    if pc > 0:
        c = rrect(80, 228, 200, 96, 20, BRANCO, NOITE, 3, (5, 6))
        c += text(180, 274, '0,0 km', 34, 800, AZUL, 'middle', -0.05)
        c += f'<rect x="104" y="290" width="152" height="8" rx="4" fill="#D3D9EE"/>'
        pm = seg(v, M['seguindo'], 2.6)
        if pm > 0:
            c += f'<rect x="104" y="290" width="{8 + 6 * E(pm):.2f}" height="8" rx="4" fill="{LARANJA_V}"/>'
        c += text(180, 314, 'meta: 5 km', 12, 800, LARANJA, 'middle', -0.02)
        s += grp(c, 0, 0, B(pc), ox=180, oy=276)
    # o corredor do app: anda até 'Seguindo um plano', depois corre
    GY = 500
    pin = seg(v, 0.3, 0.5)
    corre = v >= M['seguindo'] - 0.1
    g = chao_corre(40, 320, GY, max(0, v - M['seguindo']) * 150)
    g += art('corre' if corre else 'anda', 180 - 75, GY - 150, 150, 150, t)
    s += grp(g, 0, 18 * (1 - E(pin)), op=cl(pin * 2))
    s += tag(180, 556, 'Uns 3 meses', seg(v, M['tres'] - 0.15, 0.4), AMARELO_C, 17, NOITE)
    s += text(180, 600, 'no seu ritmo', 16, 800, CREME, 'middle', -0.03, op=E(seg(v, M['ritmo'] - 0.1, 0.4)))
    return s


# ------------------------------------------------------------------ cena 2: semana 1 (corre 1, caminha 2)
U = BAR_W / 3          # 1 minuto na semana 1 (ciclo de 3 min)


def cena2(t, v):
    wc = 76 * E(seg(v, M['corre1'] - 0.1, 0.45))
    ww = 152 * E(seg(v, M['caminha1'] - 0.1, 0.45))
    ph, modo = ciclo(v, M['repete'] + 0.4, 1 / 3)
    if modo is None:
        modo = 'corre' if M['corre1'] - 0.15 <= v < M['caminha1'] - 0.15 else 'anda'
    leg = [(LARANJA_V, 'corre 1 min', E(seg(v, M['corre1'], 0.35))), (CAMINHA_FILL, 'caminha 2 min', E(seg(v, M['caminha1'], 0.35)))]
    s = semana_card(t, v, 'Semana 1 de 14', 1 * E(seg(v, M['primeira'] + 0.2, 0.5)), wc, ww, leg,
                    ('Repete 6 vezes', E(seg(v, M['repete'] - 0.1, 0.4))), modo, ph, lbl=E(seg(v, M['corre1'] - 0.15, 0.3)))
    # as duas etiquetas ocupam o mesmo lugar: a segunda entra quando a primeira sai
    po = E(seg(v, M['proposito'] - 0.3, 0.22))
    s += grp(tag(180, 560, 'Parece pouco?', seg(v, M['parece'] - 0.1, 0.4), BRANCO, 15, AZUL), 0, 0, 1 - 0.15 * po, op=1 - po, ox=180, oy=560)
    s += tag(180, 560, 'É de propósito.', seg(v, M['proposito'] - 0.08, 0.4), AMARELO_C, 15, NOITE)
    return s


# ------------------------------------------------------------------ cena 3: semana 4 (2 e 2)
def cena3(t, v):
    wc = 114 * E(seg(v, M['dois4'] - 0.1, 0.45))
    ww = 114 * E(seg(v, M['caminhando4'] - 0.1, 0.45))
    ph, modo = ciclo(v, M['caminhando4'] + 0.5, 0.5)
    if modo is None:
        modo = 'corre' if M['dois4'] - 0.15 <= v < M['caminhando4'] - 0.15 else 'anda'
    n = 1 + 3 * E(seg(v, M['sem4'] + 0.3, 0.6))
    leg = [(LARANJA_V, 'corre 2 min', E(seg(v, M['dois4'], 0.35))), (CAMINHA_FILL, 'caminha 2 min', E(seg(v, M['caminhando4'], 0.35)))]
    s = semana_card(t, v, 'Semana 4 de 14', n, wc, ww, leg, ('Repete 6 vezes', E(seg(v, M['caminhando4'] + 0.4, 0.4))), modo, ph, lbl=E(seg(v, M['dois4'] - 0.15, 0.3)))
    s += tag(180, 560, 'Já dobrou!', seg(v, M['correndo4'] - 0.05, 0.4), AMARELO_C, 16, NOITE)
    return s


# ------------------------------------------------------------------ cena 4: semana 8 (7 e 2) vira semana 12 (20 sem parar)
def cena4(t, v):
    dz = M['doze']
    pm = E(seg(v, dz - 0.05, 0.6))          # morph 8 -> 12
    wc8 = 177 * E(seg(v, M['sete'] - 0.1, 0.5))
    ww8 = 51 * E(seg(v, M['sete'] + 0.6, 0.4))
    wc = lerp(wc8, BAR_W, pm)
    ww = lerp(ww8, 0, pm)
    n = lerp(4 + 4 * E(seg(v, M['sem8'] + 0.3, 0.6)), 12, pm)
    if v < dz - 0.05:
        ph, modo = ciclo(v, M['sete'] + 1.3, 7 / 9, 2.8)
        if modo is None: modo = 'corre' if v >= M['sete'] - 0.15 else 'anda'
        leg = [(LARANJA_V, 'corre 7 min', E(seg(v, M['sete'], 0.35))), (CAMINHA_FILL, 'caminha 2 min', E(seg(v, M['sete'] + 0.6, 0.35)))]
        linha = ('Repete 3 vezes', E(seg(v, M['sete'] + 0.9, 0.4)))
        tit, top = 'Semana 8 de 14', 1.0
    else:
        ph, modo = None, 'corre'
        leg = [(LARANJA_V, 'corre 20 min', E(seg(v, M['vinte'] - 0.1, 0.35)))]
        linha = ('Treinos de 18, 20 e 22 min', E(seg(v, M['vinte'] + 0.3, 0.4)))
        tit, top = 'Semana 12 de 14', E(seg(v, dz - 0.05, 0.35))
    rot = None
    s = semana_card(t, v, tit, n, wc, ww, leg, linha, modo, ph, rot, top, E(seg(v, M['sete'] - 0.15, 0.3)))
    pb = seg(v, M['semparar'] - 0.05, 0.4)
    if pb > 0:
        s += grp(badge(0, 0, True, 15, 3), 300, 222, B(pb))
    po = seg(v, dz - 0.35, 0.3)
    s += grp(tag(180, 560, '7 min de uma vez', seg(v, M['correndo8'] - 0.1, 0.4), BRANCO, 15, AZUL), op=1 - po)
    s += tag(180, 560, 'Sem parar!', seg(v, M['semparar'] - 0.05, 0.4), AMARELO_C, 17, NOITE)
    return s


# ------------------------------------------------------------------ cena 5: semana 14, os 5 km
GY5 = 478
FLAG_X = 196
_rng = random.Random(7)
CONF = [(_rng.uniform(-2.6, -0.5), _rng.uniform(140, 300), _rng.uniform(0, 360), _rng.uniform(-500, 500),
         _rng.choice([AMARELO_C, LARANJA_V, BRANCO, VERDE, '#7FA6FF']), _rng.uniform(5, 9)) for _ in range(34)]


def confete(cx, cy, dt):
    if dt <= 0 or dt > 2.2: return ''
    s = ''
    op = 1 - seg(dt, 0.85, 0.4)
    for ang, sp, r0, vr, cor, sz in CONF:
        x = cx + math.cos(ang) * sp * dt
        y = cy + math.sin(ang) * sp * dt + 0.5 * 420 * dt * dt
        s += (f'<rect x="{-sz / 2:.2f}" y="{-sz / 4:.2f}" width="{sz:.2f}" height="{sz / 2:.2f}" fill="{cor}" '
              f'transform="translate({x:.2f} {y:.2f}) rotate({r0 + vr * dt:.1f})"/>')
    return f'<g opacity="{op:.3f}">{s}</g>'


def chegada_chao(x, y):
    s = ''
    for i in range(2):
        for j in range(4):
            if (i + j) % 2 == 0:
                s += f'<rect x="{x + i * 6:.2f}" y="{y + 2 + j * 4:.2f}" width="6" height="4" fill="{NOITE}"/>'
            else:
                s += f'<rect x="{x + i * 6:.2f}" y="{y + 2 + j * 4:.2f}" width="6" height="4" fill="{BRANCO}"/>'
    return s


def cena5(t, v):
    s = words_line(180, 214, [('Semana', CREME), ('14', AMARELO_C)], 32, 800, -0.045,
                   [seg(v, M['semana14'] - 0.1, .3), seg(v, M['catorze'] - 0.05, .3)])
    pt = seg(v, M['sem14'] - 0.1, 0.4)
    s += grp(trilha14(66, 236, 228, 12 + 2 * E(seg(v, M['catorze'], 0.6)), 7, 3, LARANJA_V, '#7F95D8'), 0, 0, op=cl(pt * 2))
    # chão, linha de chegada e bandeira 5K
    s += f'<path d="M 30 {GY5} L 330 {GY5}" stroke="{CREME}" stroke-width="3" stroke-linecap="round" opacity=".5"/>'
    s += chegada_chao(FLAG_X - 6, GY5)
    s += bandeira(FLAG_X, GY5, '5K')
    # corredor do app chega na bandeira em 'cinco'
    chega = M['cinco2'] - 0.05
    T_ENTRA = CENAS[4][1] + 0.3  # só depois que a cena terminou de entrar
    if v < T_ENTRA:
        x = -400
    elif v < chega:
        x = lerp(-60, FLAG_X + 8, cl((v - T_ENTRA) / (chega - T_ENTRA)))
    else:
        x = lerp(FLAG_X + 8, 268, E(seg(v, chega, 0.7)))
    s += chao_corre(30, 330, GY5 + 6, max(0, v - chega) * 160, op=0.0)
    s += art('corre', x - 85, GY5 - 180, 170, 180, t)
    dt = v - (chega + 0.05)
    s += confete(FLAG_X + 30, GY5 - 160, dt)
    pk = seg(v, M['km'] - 0.15, 0.45)
    if pk > 0:
        pl, ww = pill(0, 0, '5,0 km', 22, VERDE, BRANCO, 800, 3, (4, 5), padx=24, h=46)
        pl += grp(badge(0, 0, True, 13, 3), ww / 2 - 4, -20, B(seg(v, M['km'] + 0.2, 0.4)))
        s += grp(pl, 180, 550.7, B(pk))
    return s


# ------------------------------------------------------------------ cena 6: 3 treinos por semana, com descanso; repetir tudo bem
SEMANA = [('Seg', 1), ('Ter', 0), ('Qua', 1), ('Qui', 0), ('Sex', 1), ('Sáb', 0), ('Dom', 0)]


def refaz(cx, cy, r=7, cor=AZUL):
    a0, a1 = math.radians(-60), math.radians(240)
    x0, y0 = cx + r * math.cos(a0), cy + r * math.sin(a0)
    x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
    return (f'<path d="M {x0:.2f} {y0:.2f} A {r} {r} 0 1 1 {x1:.2f} {y1:.2f}" fill="none" stroke="{cor}" stroke-width="2.4" stroke-linecap="round"/>'
            f'<path d="M {x0 - 4:.2f} {y0 - 3:.2f} L {x0:.2f} {y0:.2f} L {x0 + 1:.2f} {y0 - 5:.2f}" fill="none" stroke="{cor}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>')


def cena6(t, v):
    s = card(CX, CY, CW, CH, 'Toda semana')
    w_, gap = 30, 5
    x0 = 180 - (7 * w_ + 6 * gap) / 2
    for i, (lab, corre) in enumerate(SEMANA):
        x = x0 + i * (w_ + gap)
        pd = seg(v, M['treinos'] - 0.2 + i * 0.06, 0.35)
        if pd <= 0: continue
        on = corre and v > M['treinos'] + 0.2
        b = text(x + w_ / 2, 270, lab, 10.5, 800, AZUL, 'middle', -0.02)
        b += rrect(x, 278, w_, 40, 9, LARANJA_V if on else BOX_AM, NOITE, 2.2, (2, 3))
        if corre:
            b += grp(tenis_icone(0, 0, 0.36), x + w_ / 2 - 1, 298, B(seg(v, M['treinos'] + 0.25 + i * 0.08, 0.3)))
        else:
            b += C.zz(x + w_ / 2, 299, 1.0, E(seg(v, M['descanso'] - 0.1 + i * 0.05, 0.35)))
        s += grp(b, 0, 8 * (1 - E(pd)), op=cl(pd * 1.6))
    s += text(180, 352, '3 treinos por semana', 14, 800, AZUL, 'middle', -0.02, op=E(seg(v, M['treinos'] + 0.3, 0.4)))
    s += text(180, 373, 'com descanso entre eles', 13, 600, AZUL, 'middle', -0.02, op=E(seg(v, M['descanso'] - 0.1, 0.4)))
    pdv = E(seg(v, M['se'] - 0.3, 0.4))
    s += f'<path d="M 74 396 L 286 396" stroke="{AZUL}" stroke-width="1.6" opacity="{0.25 * pdv:.3f}"/>'
    s += text(180, 426, 'Se precisar,', 13, 600, AZUL, 'middle', -0.02, op=E(seg(v, M['se'] - 0.1, 0.4)))
    pr = seg(v, M['repetir'] - 0.1, 0.4)
    if pr > 0:
        lbl = 'Repetir a semana'
        lw = tw(lbl, 14, 800, -0.02)
        bw_ = lw + 22 + 36
        b = rrect(-bw_ / 2, -19, bw_, 38, 19, BOX_AM, NOITE, 2.5, (3, 4))
        rot = 360 * E(seg(v, M['repetir'] + 0.2, 0.8))
        b += f'<g transform="translate({-bw_ / 2 + 26:.2f} 0) rotate({rot:.1f})">{refaz(0, 0)}</g>'
        b += text(-bw_ / 2 + 40, 5, lbl, 14, 800, AZUL, 'start', -0.02)
        pb = seg(v, M['tudobem'] - 0.25, 0.4)
        if pb > 0:
            b += grp(badge(0, 0, True, 12, 2.6), bw_ / 2 - 2, -17, B(pb))
        s += grp(b, 180, 466, B(pr))
    s += tag(180, 560, 'Tudo bem.', seg(v, M['tudobem'] - 0.25, 0.4), AMARELO_C, 17, NOITE)
    return s


# ------------------------------------------------------------------ fecho: logo + telas reais do app + botão
SCR_W, SCR_H = 200, 301
SRC_Y0 = 70                 # recorte da tela original (432x936): linhas 70..720
SC_IMG = SCR_W / 432
T_CORRE = M['aviso'] + 0.2
T_CAMINHA = M['caminhar'] - 0.15
J0 = FECHO + 0.35


def quadro(nome, v):
    if nome == 'jornada':
        i = int(cl((v - J0) / (M['app'] + 0.2 - J0)) * 135) + 60
    elif nome == 'corre':
        i = int(cl((v - T_CORRE) * 30, 0, 119))
    else:
        i = int(cl((v - T_CAMINHA) * 30, 0, 119))
    return f'/home/user/r2/app/{nome}/{i + 1:04d}.png'


def tela(nome, v, sx, sy, dx=0.0):
    return (f'<image href="{quadro(nome, v)}" x="{sx + dx:.2f}" y="{sy - SRC_Y0 * SC_IMG:.2f}" '
            f'width="{SCR_W}" height="{936 * SC_IMG:.2f}" preserveAspectRatio="none"/>')


def celular(cx, cy, sc, v):
    if sc <= 0.001: return ''
    BZ = 4.5
    W_, H_ = SCR_W + 2 * BZ, SCR_H + 2 * BZ
    x0, y0 = -W_ / 2, -H_ / 2
    s = rrect(x0, y0, W_, H_, 26, '#10183A', NOITE, 2, (5, 6))
    sx, sy = x0 + BZ, y0 + BZ
    s += f'<clipPath id="cel"><rect x="{sx}" y="{sy}" width="{SCR_W}" height="{SCR_H}" rx="22"/></clipPath>'
    pc = IO(seg(v, T_CORRE, 0.4))
    pw = IO(seg(v, T_CAMINHA, 0.4))
    if pc < 1:
        inner = tela('jornada', v, sx, sy, -SCR_W * pc)
        if pc > 0: inner += tela('corre', v, sx, sy, SCR_W * (1 - pc))
    elif pw < 1:
        inner = tela('corre', v, sx, sy, -SCR_W * pw)
        if pw > 0: inner += tela('caminha', v, sx, sy, SCR_W * (1 - pw))
    else:
        inner = tela('caminha', v, sx, sy)
    s += f'<g clip-path="url(#cel)">{inner}</g>'
    return grp(s, cx, cy, sc)


def botao():
    """botão de CTA pequeno (regra do Wesley): texto 14 px, altura 34, largura justa."""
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
    s = logo(180, 80, 30, t=v, t0=FECHO + 0.05)
    pcel = seg(v, FECHO + 0.25, 0.5)
    s += celular(180, 364, B(pcel), v)
    tb = M['comeca'] - 0.1
    pb = seg(v, tb, 0.5)
    pulse = 1 + 0.035 * max(0, math.sin((v - tb - 0.6) * 4.2)) if v > tb + 0.6 else 1
    s += grp(botao(), 180, 576, B(pb) * pulse)
    return s


DY = {'s1': -46.0, 's2': -18.0, 's3': -18.0, 's4': -18.0, 's5': -18.0, 's6': -18.0, 'fecho': -18.3}
DY_MINI = -18.0

FUN = {'s1': cena1, 's2': cena2, 's3': cena3, 's4': cena4, 's5': cena5, 's6': cena6, 'fecho': fecho}


def mini(op=1.0, dy=0.0, kind='L'):
    if op <= 0: return ''
    cb, ca = AMARELO_C, CREME
    return f'<g opacity="{op:.3f}">{logo(180, 96 + DY_MINI + dy, 23, cb, ca, sw=2)}</g>'


def mini_state(v):
    pin = seg(v, CENAS[1][1] + 0.25, 0.45)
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
            out.append(grp(FUN[nome](t, v), 0, DY[nome]))
        elif nome == 's1':
            out.append(grp(FUN[nome](t, v), whip(v, -5, b), DY[nome]))
        else:
            dx = whip(v, a, b)
            if abs(dx) > 400: continue
            out.append(grp(FUN[nome](t, v), dx, DY[nome]))
    out.append('</svg>')
    return ''.join(out)
