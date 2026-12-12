"""Motion do roteiro 11: 'Aperta o play e vai'. Laranja e azul intercalando.
Cada quadro é função pura do tempo t. A narração (um take só) é cortada em trechos e posta na linha do tempo do vídeo:
v = tempo do vídeo menos OFF. Tempos das palavras em M já estão em v."""
import sys, os, math, json
sys.path.insert(0, '/home/user/r11/tools')
os.environ['PAL'] = 'padrao'
import lib
from lib import *
import base
from base import card, tag, painel, whip, chao_corre, Passada, boneco, _tenis, CX, CY, CW, CH, WIPE_C
from props import nota

OFF = 0.25
_W = json.load(open('/home/user/r11/aud/marcas.json'))
# trechos da narração: (início no arquivo, fim no arquivo, onde entra no vídeo)
SEGS = [('A', 0.00, 3.95, 0.00), ('B', 3.95, 8.00, 4.40), ('C', 8.00, 13.50, 8.70), ('D', 13.50, 17.68, 14.55),
        ('J1', 17.68, 18.85, 19.00), ('E', 18.85, 22.62, 20.55), ('J2', 22.62, 23.83, 24.55),
        ('F', 23.83, 29.40, 26.15), ('G', 29.40, 34.89, 33.00), ('H', 34.89, 36.68, 39.20)]


def vt(src):
    for _, a, b, v0 in SEGS:
        if a <= src < b: return v0 + src - a
    return SEGS[-1][3] + src - SEGS[-1][1]


M = {k: vt(v[0]) for k, v in _W.items()}
MF = {k: vt(v[1] - 0.001) for k, v in _W.items()}
VOZ_FIM = SEGS[-1][3] + SEGS[-1][2] - SEGS[-1][1]
DUR = OFF + VOZ_FIM + 3.3
FECHO = 38.85
VOZ_DUR = VOZ_FIM
CENAS = [('s1', -1.0, 4.25, 'L'), ('s2', 4.25, 8.55, 'A'), ('s3', 8.55, 14.35, 'L'), ('s4', 14.35, 20.35, 'A'),
         ('s5', 20.35, 25.95, 'L'), ('s6', 25.95, 32.85, 'A'), ('s7', 32.85, FECHO, 'L'), ('fecho', FECHO, 999, 'A')]
BTN, BTN_TXT = AMARELO_C, NOITE
CAMINHA_FILL = '#DCE6FF'
APP_LAR = '#E24A15'

# momentos (v)
T_TOCA_MUS = M['favorita'] + 0.15      # dedo dá play na playlist: a música começa aqui
T_ABRE = M['abre'] - 0.05             # troca para o app
T_PLAY = M['play'] + 0.05             # dedo toca 'Começar treino'
T_PLAYER = T_PLAY + 0.25              # tela real do treino
T_APAGA = M['apaga'] - 0.1
T_GUARDA = M['guarda'] - 0.05
T_VOZ = M['voz'] - 0.05
T_J1 = SEGS[4][3] - 0.05
T_J2 = SEGS[6][3] - 0.05
T_BAT = M['batida'] - 0.1
T_TRES = M['três'] - 0.05
T_TOQUE160 = M['velocidades'] + 0.55
T_BEAT0 = T_TOQUE160 + 0.15
T_BEAT1 = CENAS[5][2] - 0.1
DUCKS = [(T_VOZ, MF['certa'] + 0.05), (T_J1, T_J1 + 1.25), (T_J2, T_J2 + 1.25)]


def k(t):
    return t - OFF


# ------------------------------------------------------------------ peças comuns
def titulo2(v, l1, l2, t1, t2, y1=150, size=26, size2=None, y2=None):
    """duas linhas centralizadas; l = [(palavra, cor)], entram palavra a palavra a partir de t1/t2."""
    size2 = size2 or size
    y2 = y2 or y1 + size2 * 1.3
    s = words_line(180, y1, l1, size, 800, -0.045, [seg(v, t1 + i * 0.1, .3) for i in range(len(l1))])
    if l2:
        s += words_line(180, y2, l2, size2, 800, -0.045, [seg(v, t2 + i * 0.1, .3) for i in range(len(l2))])
    return s


def toque(x, y, v, t0):
    """toque do dedo: bolinha que aperta e anel que abre."""
    d = v - t0
    if d < -0.35 or d > 0.7: return ''
    s = ''
    if d < 0.15:
        a = cl((d + 0.35) / 0.3)
        r = lerp(16, 11, cl((d + 0.05) / 0.2))
        s += f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{BRANCO}" opacity="{0.75 * a:.3f}" stroke="{NOITE}" stroke-width="2"/>'
    if d > 0:
        p = cl(d / 0.6)
        s += f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{10 + 26 * E(p):.2f}" fill="none" stroke="{BRANCO}" stroke-width="{3 * (1 - p) + 0.3:.2f}" opacity="{1 - p:.3f}"/>'
    return s


SCR_W, SCR_H = 200, 301
SRC_Y0 = 70
SC_IMG = SCR_W / 432
CSS = SCR_W / 390                 # 1 px de CSS do app em unidades do desenho


def quadro(nome, v, t0):
    i = int(((v - t0) * 30) % 120)
    return f'/home/user/r11/app/{nome}/{i + 1:04d}.png'


def tela_real(nome, v, t0, sx, sy, dx=0.0):
    return (f'<image href="{quadro(nome, v, t0)}" x="{sx + dx:.2f}" y="{sy - SRC_Y0 * SC_IMG:.2f}" '
            f'width="{SCR_W}" height="{936 * SC_IMG:.2f}" preserveAspectRatio="none"/>')


def celular(cx, cy, sc, inner_fn, cid='cel', rot=0.0):
    """moldura do celular; inner_fn(sx, sy) desenha a tela (200x301)."""
    if sc <= 0.001: return ''
    BZ = 4.5
    W_, H_ = SCR_W + 2 * BZ, SCR_H + 2 * BZ
    x0, y0 = -W_ / 2, -H_ / 2
    s = rrect(x0, y0, W_, H_, 26, '#10183A', NOITE, 2, (5, 6))
    sx, sy = x0 + BZ, y0 + BZ
    s += f'<clipPath id="{cid}"><rect x="{sx}" y="{sy}" width="{SCR_W}" height="{SCR_H}" rx="22"/></clipPath>'
    s += f'<g clip-path="url(#{cid})">{inner_fn(sx, sy)}</g>'
    return grp(s, cx, cy, sc, rot=rot)


# ------------------------------------------------------------------ telas desenhadas (playlist genérica, Hoje, modo bolso)
DEFS_X = ('<filter id="borra" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="7"/></filter>'
          '<filter id="borra2" x="-10%" y="-60%" width="120%" height="220%"><feGaussianBlur stdDeviation="1.6"/></filter>')


def tela_musica(sx, sy, v):
    """player de música genérico, sem marca: capa desfocada, faixas borradas, botão de play."""
    s = f'<rect x="{sx}" y="{sy}" width="{SCR_W}" height="{SCR_H}" fill="#161A2E"/>'
    cx = sx + SCR_W / 2
    s += text(cx, sy + 30, 'Minha playlist', 10.5, 800, '#C9CEE3', 'middle', -0.02)
    # capa desfocada
    cw = 108
    x, y = cx - cw / 2, sy + 44
    s += f'<clipPath id="capa"><rect x="{x}" y="{y}" width="{cw}" height="{cw}" rx="10"/></clipPath>'
    s += (f'<g clip-path="url(#capa)"><rect x="{x}" y="{y}" width="{cw}" height="{cw}" fill="#3B4FA8"/>'
          f'<g filter="url(#borra)"><circle cx="{x + 30}" cy="{y + 34}" r="34" fill="{LARANJA_V}"/>'
          f'<circle cx="{x + 84}" cy="{y + 70}" r="30" fill="{AMARELO_C}"/><circle cx="{x + 40}" cy="{y + 96}" r="26" fill="#8CCBEF"/></g></g>')
    s += f'<rect x="{cx - 46}" y="{sy + 165}" width="92" height="8" rx="4" fill="#E8EBF6" filter="url(#borra2)"/>'
    s += f'<rect x="{cx - 30}" y="{sy + 180}" width="60" height="6" rx="3" fill="#6B728F" filter="url(#borra2)"/>'
    # botão de play / pausa
    tocando = v >= T_TOCA_MUS
    pb = 1 - 0.12 * math.exp(-max(0, v - T_TOCA_MUS) * 10) if tocando else 1
    bx, by = cx, sy + 214
    b = f'<circle cx="0" cy="0" r="18" fill="{LARANJA_V}"/>'
    if tocando:
        b += '<rect x="-6" y="-7" width="4.2" height="14" rx="1.2" fill="#FFFFFF"/><rect x="1.8" y="-7" width="4.2" height="14" rx="1.2" fill="#FFFFFF"/>'
    else:
        b += '<path d="M -5 -8 L 8 0 L -5 8 Z" fill="#FFFFFF" stroke="#FFFFFF" stroke-width="2" stroke-linejoin="round"/>'
    s += grp(b, bx, by, pb)
    # faixas (borradas), a primeira com equalizador quando toca
    for i in range(3):
        yy = sy + 248 + i * 20
        s += f'<rect x="{sx + 22}" y="{yy}" width="14" height="14" rx="3" fill="#2C3458"/>'
        s += f'<rect x="{sx + 44}" y="{yy + 2}" width="{[92, 76, 84][i]}" height="5" rx="2.5" fill="#C9CEE3" filter="url(#borra2)"/>'
        s += f'<rect x="{sx + 44}" y="{yy + 10}" width="{[54, 62, 46][i]}" height="3.5" rx="1.75" fill="#5E6585" filter="url(#borra2)"/>'
        if i == 0 and tocando:
            for j in range(3):
                h = 3 + 7 * abs(math.sin((v - T_TOCA_MUS) * (7 + 2 * j) + j))
                s += f'<rect x="{sx + 168 + j * 4.5:.2f}" y="{yy + 12 - h:.2f}" width="3" height="{h:.2f}" rx="1" fill="{LARANJA_V}"/>'
    return s


def tela_hoje(sx, sy, v, t):
    """a tela inicial do app com o treino de hoje (cartão + 'Começar treino')."""
    f = CSS
    s = f'<rect x="{sx}" y="{sy}" width="{SCR_W}" height="{SCR_H}" fill="{CREME}"/>'
    s += text(sx + 16, sy + 34, 'Olá!', 13, 800, AZUL, 'start', -0.03)
    s += text(sx + 16, sy + 48, 'Bora pro treino de hoje?', 8.5, 600, '#34479A', 'start', -0.01)
    x, y, w, h = sx + 14, sy + 62, SCR_W - 28, 214
    s += f'<rect x="{x + 2}" y="{y + 2}" width="{w}" height="{h}" rx="{20 * f:.1f}" fill="{AZUL}"/>'
    s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{20 * f:.1f}" fill="{BRANCO}" stroke="{AZUL}" stroke-width="1.6"/>'
    pl, ww = pill(0, 0, 'Hoje', 8, AMARELO_C, AZUL, 800, 1.4, None, padx=8, h=16)
    s += grp(pl, x + 12 + ww / 2, y + 16)
    s += text(x + w - 12, y + 19, '30 min', 8, 800, '#34479A', 'end', -0.01)
    s += art('corre', x + w / 2 - 46, y + 30, 92, 100, t)
    s += text(x + w / 2, y + 150, 'Semana 4, treino 2', 11.5, 800, AZUL, 'middle', -0.03)
    s += text(x + w / 2, y + 164, 'Corre 2 min, caminha 2 min', 7.6, 600, '#34479A', 'middle', -0.01)
    # botão Começar treino (.btn: laranja, borda azul 3px, sombra 4px)
    bw, bh = w - 24, 26
    press = 1 - 0.05 * math.exp(-((v - T_PLAY) * 9) ** 2) if abs(v - T_PLAY) < 0.5 else 1
    b = (f'<rect x="{-bw / 2 + 2}" y="{-bh / 2 + 2}" width="{bw}" height="{bh}" rx="{bh / 2}" fill="{AZUL}"/>'
         f'<rect x="{-bw / 2}" y="{-bh / 2}" width="{bw}" height="{bh}" rx="{bh / 2}" fill="{LARANJA}" stroke="{AZUL}" stroke-width="1.6"/>')
    b += text(0, 3.4, 'Começar treino', 9.5, 800, CREME, 'middle', -0.02)
    s += grp(b, x + w / 2, y + 190, press)
    return s


def tela_bolso(sx, sy, v, op=1.0):
    """modo bolso do app: tela preta, nome da fase, tempo e anel em cinza escuro."""
    f = CSS
    s = f'<rect x="{sx}" y="{sy}" width="{SCR_W}" height="{SCR_H}" fill="#000"/>'
    if op <= 0: return s
    rest = max(0, 120 - (v - T_PLAYER) - 1)
    tm = f'{int(rest // 60)}:{int(rest % 60):02d}'
    cx = sx + SCR_W / 2
    top = sy + SCR_H / 2 - 128 * f
    g = text(cx, top + 22 * f, 'Corre', 22 * f, 800, '#6e6e6e', 'middle', -0.02)
    g += text(cx, top + (26 + 4 + 56) * f, tm, 64 * f, 800, '#8a8a8a', 'middle', -0.04)
    ry = top + (26 + 4 + 67 + 34 + 38) * f
    r = 33 * f
    prog = cl((120 - rest) / 120)
    g += f'<circle cx="{cx:.2f}" cy="{ry:.2f}" r="{r:.2f}" fill="none" stroke="#1c1c1c" stroke-width="{5 * f:.2f}"/>'
    a1 = -math.pi / 2 + 2 * math.pi * max(prog, 0.02)
    lg = 1 if prog > 0.5 else 0
    g += (f'<path d="M {cx:.2f} {ry - r:.2f} A {r:.2f} {r:.2f} 0 {lg} 1 {cx + r * math.cos(a1):.2f} {ry + r * math.sin(a1):.2f}" '
          f'fill="none" stroke="#8a8a8a" stroke-width="{5 * f:.2f}" stroke-linecap="round"/>')
    by = ry + r + 12 * f + 13.5 * f
    g += text(cx, by, 'Segura o dedo na tela', 13.5 * f, 600, '#4d4d4d', 'middle', 0)
    g += text(cx, by + 19 * f, 'pra voltar', 13.5 * f, 600, '#4d4d4d', 'middle', 0)
    return s + f'<g opacity="{op:.3f}">{g}</g>'


# ------------------------------------------------------------------ cena 1: olhar o relógio não funciona
def _p1(v):
    """o cheinho corre e trava toda vez que olha o relógio."""
    kk = 1.0
    for a in LOOKS:
        kk = min(kk, 1 - 0.85 * cl((v - a) / 0.2) * (1 - cl((v - a - 0.75) / 0.25)))
    return dict(k=kk, T=0.8, Lland=28, Lpush=40, lift=36, heel=8, vel=280)


LOOKS = [0.95, 2.45]
PAS1 = Passada(-1.5, 5.0, _p1)
GY1 = 470


def relogio(cx, cy, sc, txt):
    s = (f'<rect x="-13" y="-38" width="26" height="76" rx="8" fill="{AZUL}" stroke="{NOITE}" stroke-width="2.4"/>'
         f'<rect x="-27" y="-27" width="54" height="54" rx="15" fill="{NOITE}" transform="translate(3 4)"/>'
         f'<rect x="-27" y="-27" width="54" height="54" rx="15" fill="{BRANCO}" stroke="{NOITE}" stroke-width="3"/>')
    s += text(0, 6.5, txt, 17, 800, AZUL, 'middle', -0.05)
    return grp(s, cx, cy, sc)


def cena1(t, v):
    s = titulo2(v, [('Corre', CREME), ('ou', CREME), ('caminha?', AMARELO_C)],
                [('Não', CREME), ('precisa', CREME), ('olhar.', AMARELO_C)], -0.15, M['não'] - 0.1)
    # chão e o cheinho (o que não sabe) travando a cada olhada no relógio
    pin = seg(v, 0.1, 0.5)
    d = PAS1.dist(v) * 0.5
    g = chao_corre(46, 314, GY1 + 4, d, col=CREME)
    base.FONES_GORDO, base.FONES, base.ETIQ = False, False, False
    cara = 'feliz'
    for a in LOOKS:
        if a - 0.05 < v < a + 1.0: cara = 'cansado'
    g += f'<g transform="translate(176 {GY1}) scale(0.58)">{boneco(PAS1, v, cara=cara, gordo=True)}</g>'
    s += grp(g, 0, 20 * (1 - E(pin)), op=cl(pin * 2))
    # relógio que salta a cada olhada, com dúvida
    for i, (a, txt) in enumerate(zip(LOOKS, ('0:30', '1:00'))):
        p = seg(v, a, 0.35)
        po = seg(v, a + 0.95, 0.25)
        if p > 0 and po < 1:
            s += grp(relogio(0, 0, 1, txt), 260, 300, B(p), rot=8 - 16 * i, op=1 - po)
            q = seg(v, a + 0.2, 0.3)
            s += grp(text(0, 0, '?', 26, 800, AMARELO_C, 'middle', 0), 300, 262, B(q), rot=12, op=1 - po)
    # traço de olhar
    return s


# ------------------------------------------------------------------ cena 2: sua playlist, seu treino
def cena2(t, v):
    s = titulo2(v, [('Sua', CREME), ('playlist.', AMARELO_C)], [('Seu', CREME), ('treino.', AMARELO_C)],
                M['Coloca'] - 0.1, M['app'] - 0.15)
    pc = seg(v, CENAS[1][1] + 0.05, 0.5)
    pt = IO(seg(v, T_ABRE, 0.45))
    pp = seg(v, T_PLAYER, 0.25)

    def inner(sx, sy):
        g = ''
        if pt < 1:
            g += grp(tela_musica(sx, sy, v), -SCR_W * pt, 0)
        if pt > 0:
            g += grp(tela_hoje(sx, sy, v, t), SCR_W * (1 - pt), 0)
        if pp > 0:
            g += f'<g opacity="{pp:.3f}">{tela_real("corre", v, T_PLAYER, sx, sy)}</g>'
        return g
    s += celular(180, 380, B(pc), inner, 'c2')
    # toques: play da playlist e 'Começar treino'
    s += toque(180, 380 - 150.5 + 214, v, T_TOCA_MUS)
    s += toque(180, 380 - 150.5 + 62 + 190, v, T_PLAY)
    # notinhas subindo do celular quando a música começa
    if v > T_TOCA_MUS:
        for i in range(4):
            a = ((v - T_TOCA_MUS) * 0.7 + i * 0.25) % 1
            op = cl(a / 0.15) * cl((1 - a) / 0.3) * cl((v - T_TOCA_MUS) * 3)
            x = (62 if i % 2 == 0 else 298) + 10 * math.sin(a * 6 + i)
            s += f'<g transform="translate({x:.2f} {360 - 120 * a:.2f})">{nota(16, i % 2, op)}</g>'
    return s


# ------------------------------------------------------------------ cena 3: tela apagada, treino rolando
def _p3(v):
    return dict(k=1, T=0.72, Lland=30, Lpush=44, lift=44, heel=8, vel=300)


PAS3 = Passada(8.0, 22.0, _p3)


def cena3(t, v):
    s = titulo2(v, [('Tela', CREME), ('apagada.', AMARELO_C)], [('Treino', CREME), ('rolando.', AMARELO_C)],
                M['apaga'] - 0.15, M['escuta'] - 0.35)
    pd = cl((v - T_APAGA) / 0.6)          # tela escurecendo
    pb = cl((v - T_APAGA - 0.5) / 0.4)    # modo bolso aparece
    pg = IO(seg(v, T_GUARDA, 0.7))        # celular vai pro canto

    def inner(sx, sy):
        g = tela_real('corre', v, T_PLAYER, sx, sy)
        if pd > 0:
            g += f'<rect x="{sx}" y="{sy}" width="{SCR_W}" height="{SCR_H}" fill="#000" opacity="{pd:.3f}"/>'
        if pb > 0:
            g += tela_bolso(sx, sy, v, pb)
        return g
    # o corredor de fone, correndo (entra quando o celular vai para o canto)
    pr = seg(v, T_GUARDA + 0.25, 0.5)
    if pr > 0:
        base.FONES, base.NOTAS = True, True
        g = chao_corre(46, 314, 532, PAS3.dist(v) * 0.6, col=CREME)
        g += f'<g transform="translate(150 528) scale(0.62)">{boneco(PAS3, v, cara="feliz")}</g>'
        base.FONES = False
        s += grp(g, 0, 16 * (1 - E(pr)), op=cl(pr * 2))
    cx, cy, sc = lerp(180, 290, pg), lerp(380, 440, pg), lerp(1.0, 0.34, pg)
    s += celular(cx, cy, B(seg(v, CENAS[2][1] - 0.2, 0.4)) * sc, inner, 'c3', rot=8 * pg)
    s += toque(180, 380 - 150.5 + 62 + 190, v, T_PLAY) if v < CENAS[2][1] + 0.3 else ''
    return s


# ------------------------------------------------------------------ cenas 4 e 5: música por baixo, voz por cima
def duck(v):
    """0 = música cheia, 1 = música abaixada para a voz."""
    d = 0.0
    for a, b in DUCKS:
        d = max(d, cl((v - a + 0.1) / 0.25) * (1 - cl((v - b) / 0.35)))
    return d


def onda(x, y, w, h, v, amp, cor, n=34, seed=0.0):
    s = ''
    bw = w / n
    for i in range(n):
        a = 0.35 + 0.65 * abs(math.sin(i * 1.7 + seed) * math.sin(v * (5.5 + (i % 5)) + i * 0.9))
        hh = max(2.5, h * a * amp)
        s += f'<rect x="{x + i * bw + bw * 0.18:.2f}" y="{y - hh / 2:.2f}" width="{bw * 0.64:.2f}" height="{hh:.2f}" rx="{bw * 0.32:.2f}" fill="{cor}"/>'
    return s


def nivel(x, y, w, rot, p, cor, icone=''):
    s = text(x, y + 4.5, rot, 13, 800, AZUL, 'start', -0.02)
    bx = x + 70
    bw = w - 70
    s += f'<rect x="{bx}" y="{y - 6}" width="{bw}" height="12" rx="6" fill="#E3E8F6"/>'
    s += f'<rect x="{bx}" y="{y - 6}" width="{max(12, bw * p):.2f}" height="12" rx="6" fill="{cor}" stroke="{NOITE}" stroke-width="1.6"/>'
    return s


def joelho_fala(v, t, t0, frase, cor, x=78, y=612):
    """o Joelho aparece e fala a frase do app num balão."""
    p = seg(v, t0 - 0.1, 0.4)
    po = seg(v, t0 + 1.45, 0.3)
    if p <= 0 or po >= 1: return ''
    s = grp(art('joelho', -40, -100, 80, 100, t), x, y, B(p), ox=0, oy=0, op=1 - po)
    pl, ww = pill(0, 0, frase, 17, cor, BRANCO, 800, 3, (4, 5), padx=18, h=42)
    s += grp(pl, x + 56 + ww / 2, y - 66, B(seg(v, t0, 0.35)), op=1 - po, ox=-ww / 2, oy=0)
    return s


def fone_card(v, t, titulo):
    s = card(CX, CY, CW, CH, titulo)
    dk = duck(v)
    pv = seg(v, T_VOZ - 0.3, 0.4) if titulo == 'No seu fone' else 1.0
    inner = ''
    inner += onda(72, 316, 216, 64, v, lerp(1.0, 0.32, dk), LARANJA_V, seed=1.0)
    nt = f'<g transform="translate(82 282)">{nota(12, 1, 1.0)}</g>'
    s += painel(62, 258, 236, 112, inner + nt, BOX_RS, cid='pn' + titulo[:3])
    s += nivel(66, 404, 228, 'Música', lerp(0.9, 0.3, dk), LARANJA_V)
    s += grp(nivel(66, 438, 228, 'Voz', lerp(0.08, 0.95, dk), AZUL), op=cl(pv * 2))
    return s


def cena4(t, v):
    s = fone_card(v, t, 'No seu fone')
    s += tag(180, 482, 'Música abaixa, voz entra', seg(v, T_VOZ, 0.4), AMARELO_C, 13, NOITE)
    s += joelho_fala(v, t, M['Agora'], 'Agora corre.', LARANJA_V)
    return s


BAR_X, BAR_W, BAR_Y, BAR_H = 66, 228, 300, 26


def cena5(t, v):
    s = card(CX, CY, CW, CH, 'Seu treino')
    # barra do treino: corre 2, caminha 2, corre 2 ... cabeça de leitura passa nas trocas com o aviso
    segs = [('c', 0.0, 0.25), ('w', 0.25, 0.5), ('c', 0.5, 0.75), ('w', 0.75, 1.0)]
    for kk, a, b in segs:
        x = BAR_X + BAR_W * a
        w = BAR_W * (b - a)
        s += f'<rect x="{x:.2f}" y="{BAR_Y}" width="{w:.2f}" height="{BAR_H}" rx="8" fill="{LARANJA_V if kk == "c" else CAMINHA_FILL}" stroke="{NOITE}" stroke-width="2.2"/>'
    # posição: começa antes da troca para corre (Avisa a hora de correr), cruza a troca para caminha em J2
    xa = BAR_X + BAR_W * 0.40
    xb = BAR_X + BAR_W * 0.50
    xc = BAR_X + BAR_W * 0.75
    if v < M['correr']:
        ph = lerp(xa, xb, cl((v - CENAS[4][1]) / (M['correr'] - CENAS[4][1])))
    else:
        ph = lerp(xb, xc, cl((v - M['correr']) / (T_J2 + 0.05 - M['correr'])))
    ph = min(ph, BAR_X + BAR_W * 0.80) if v < T_J2 + 2 else ph
    s += (f'<path d="M {ph:.2f} {BAR_Y - 6} L {ph:.2f} {BAR_Y + BAR_H + 6}" stroke="{NOITE}" stroke-width="3" stroke-linecap="round"/>'
          f'<path d="M {ph - 6:.2f} {BAR_Y - 12} L {ph + 6:.2f} {BAR_Y - 12} L {ph:.2f} {BAR_Y - 5} Z" fill="{NOITE}"/>')
    # alto-falantes nas trocas
    for i, (xx, t0) in enumerate(((xb, M['correr']), (xc, T_J2))):
        p = seg(v, t0 - 0.15, 0.35)
        if p > 0:
            spk = (f'<circle cx="0" cy="0" r="12" fill="{AMARELO_C}" stroke="{NOITE}" stroke-width="2.2"/>'
                   f'<path d="M -6 -3 L -3 -3 L 2 -7 L 2 7 L -3 3 L -6 3 Z" fill="{NOITE}"/>'
                   f'<path d="M 5 -4 Q 8 0 5 4" stroke="{NOITE}" stroke-width="1.8" fill="none" stroke-linecap="round"/>')
            s += grp(spk, xx, BAR_Y - 30, B(p))
    # rótulos
    s += text(BAR_X + BAR_W * 0.625, BAR_Y + 48, 'Corre', 13, 800, LARANJA, 'middle', -0.02, op=E(seg(v, M['correr'] - 0.1, 0.35)))
    s += text(BAR_X + BAR_W * 0.875, BAR_Y + 48, 'Caminha', 13, 800, AZUL, 'middle', -0.02, op=E(seg(v, M['caminhar'] - 0.1, 0.35)))
    # o corredor do app: corre ou anda conforme a cabeça
    modo = 'corre' if xb <= ph < xc else 'anda'
    s += art(modo, 180 - 60, 360, 120, 120, t)
    s += f'<path d="M 82 480 L 278 480" stroke="{AZUL}" stroke-width="2.4" stroke-linecap="round" opacity=".35"/>'
    pt = 1 - seg(v, T_J2 - 0.35, 0.25)
    s += grp(tag(180, 560, 'Você só segue.', seg(v, M['segue2'] - 0.1, 0.4), AMARELO_C, 16, NOITE), op=pt)
    s += joelho_fala(v, t, M['Agora2'], 'Agora caminha.', '#2F6BEA')
    return s


# ------------------------------------------------------------------ cena 6: batida de cadência, 3 velocidades
def _p6(v):
    return dict(k=1, T=0.75, Lland=28, Lpush=42, lift=40, heel=8, vel=300)


PAS6 = Passada(25.0, 36.0, _p6)
# primeiro pouso depois do toque vira a batida 1; as outras seguem a 160 por minuto
_P = PAS6.pousos(T_BEAT0 - 0.4, T_BEAT1 + 0.4)
BEATS = [b for b in _P if T_BEAT0 - 0.01 <= b <= T_BEAT1]

METRO = [('Sem batida', None), ('150', 150), ('160', 160), ('170', 170)]


def metro_row(cx, cy, v, sc=1.0):
    """linha 'Sem batida | 150 | 160 | 170' do player, com o estado ligado em branco."""
    fs = 12 * sc
    pads = 11 * sc
    hh = fs + 10 * sc + 6 * sc
    ws = [tw(lb, fs, 800, 0) + 2 * pads for lb, _ in METRO]
    gap = 8 * sc
    tot = sum(ws) + gap * 3
    x = cx - tot / 2
    on = 2 if v >= T_TOQUE160 else 0
    s = ''
    for i, ((lb, bpm), w) in enumerate(zip(METRO, ws)):
        pul = 1.0
        if bpm:
            tp = T_TRES + 0.18 * (i - 1)
            pul = 1 + 0.18 * math.exp(-((v - tp) * 7) ** 2)
        if i == 2 and v >= T_TOQUE160:
            pul *= 1 + 0.07 * max((math.exp(-(v - b) * 14) for b in BEATS if b <= v), default=0)
        if i == on:
            b = f'<rect x="{-w / 2:.2f}" y="{-hh / 2:.2f}" width="{w:.2f}" height="{hh:.2f}" rx="{hh / 2:.2f}" fill="{BRANCO}" stroke="{BRANCO}" stroke-width="{3 * sc * CSS:.2f}"/>'
            b += text(0, fs * 0.36, lb, fs, 800, AZUL, 'middle', 0)
        else:
            b = f'<rect x="{-w / 2:.2f}" y="{-hh / 2:.2f}" width="{w:.2f}" height="{hh:.2f}" rx="{hh / 2:.2f}" fill="none" stroke="{BRANCO}" stroke-width="{3 * sc * 0.55:.2f}"/>'
            b += text(0, fs * 0.36, lb, fs, 800, BRANCO, 'middle', 0)
        s += grp(b, x + w / 2, cy, pul)
        x += w + gap
    return s, cx - tot / 2 + ws[0] + ws[1] + 2 * gap + ws[2] / 2


def cena6(t, v):
    s = titulo2(v, [('Batida', CREME), ('de', CREME), ('cadência', AMARELO_C)], [('3', AMARELO_C), ('velocidades', CREME)],
                M['batida'] - 0.15, M['três'] - 0.1)
    pc = seg(v, CENAS[5][1] + 0.05, 0.5)
    pz = IO(seg(v, T_TOQUE160 + 0.3, 0.5))      # celular sai, corredor entra
    # painel com a linha real do metrônomo, ampliada
    pm = seg(v, T_BAT, 0.45)
    PY_ = lerp(466, 262, pz)
    if pc > 0 and pz < 0.5:
        s += grp(celular(180, lerp(362, 330, pz), B(pc) * 0.86, lambda sx, sy: tela_real('corre', v, CENAS[5][1], sx, sy),
                     'c6', 0), op=1 - 2 * pz)
    pr = seg(v, T_TOQUE160 + 0.55, 0.45)
    if pr > 0:
        base.FONES, base.NOTAS = True, False
        g = chao_corre(46, 314, 532, PAS6.dist(v) * 0.6, col=CREME)
        g += f'<g transform="translate(180 528) scale(0.62)">{boneco(PAS6, v, cara="feliz")}</g>'
        base.FONES, base.NOTAS = False, True
        # ondinha em cada pouso (pé no tempo da batida)
        for b in BEATS:
            d = v - b
            if 0 <= d < 0.35:
                p = d / 0.35
                g += f'<ellipse cx="180" cy="536" rx="{20 + 46 * E(p):.2f}" ry="{4 + 8 * E(p):.2f}" fill="none" stroke="{AMARELO_C}" stroke-width="{3 * (1 - p) + .3:.2f}" opacity="{1 - p:.3f}"/>'
        s += grp(g, 0, 18 * (1 - E(pr)), op=cl(pr * 2) * (1 - seg(v, CENAS[5][2] - 0.3, 0.3)))
    if pm > 0:
        pw, ph_ = 268, 58
        pan = (f'<rect x="{-pw / 2 + 5}" y="{-ph_ / 2 + 6}" width="{pw}" height="{ph_}" rx="20" fill="{NOITE}"/>'
               f'<rect x="{-pw / 2}" y="{-ph_ / 2}" width="{pw}" height="{ph_}" rx="20" fill="{APP_LAR}" stroke="{NOITE}" stroke-width="3"/>')
        row, x160 = metro_row(0, 0, v, 1.05)
        pan += row
        pan += toque(x160, 0, v, T_TOQUE160)
        s += grp(pan, 180, PY_, B(pm))
        # bip visual: ondas saindo do 160 a cada batida
        if v >= T_BEAT0:
            for b in BEATS:
                d = v - b
                if 0 <= d < 0.32:
                    p = d / 0.32
                    s += f'<circle cx="{180 + x160 * B(pm):.2f}" cy="{PY_:.2f}" r="{18 + 22 * E(p):.2f}" fill="none" stroke="{AMARELO_C}" stroke-width="{2.6 * (1 - p) + .3:.2f}" opacity="{1 - p:.3f}"/>'
    return s


# ------------------------------------------------------------------ cena 7: semana 1 até semana 14
def trilha14(x, y, w, n, h=8, gap=3, cor=LARANJA_V, vazio='#D3D9EE'):
    sw_ = (w - 13 * gap) / 14
    s = ''
    for i in range(14):
        xx = x + i * (sw_ + gap)
        s += f'<rect x="{xx:.2f}" y="{y:.2f}" width="{sw_:.2f}" height="{h}" rx="{h / 2}" fill="{vazio}"/>'
        f = cl(n - i)
        if f > 0.01:
            s += f'<rect x="{xx:.2f}" y="{y:.2f}" width="{sw_ * f:.2f}" height="{h}" rx="{h / 2}" fill="{cor}"/>'
    return s


def seta(x0, x1, y, cor, sw=3):
    return (f'<path d="M {x0:.2f} {y:.2f} L {x1:.2f} {y:.2f} M {x1 - 6:.2f} {y - 6:.2f} L {x1:.2f} {y:.2f} L {x1 - 6:.2f} {y + 6:.2f}" '
            f'fill="none" stroke="{cor}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>')


def cena7(t, v):
    # linha 1: Semana 1 → Semana 14 (seta desenhada); linha 2: Do zero aos 5K
    p1 = seg(v, M['Semana'] - 0.15, 0.35)
    p2 = seg(v, M['Semana14'] - 0.1, 0.35)
    fs = 22
    wa, wb = tw('Semana 1', fs, 800, -0.045), tw('Semana 14', fs, 800, -0.045)
    aw = 26
    tot = wa + aw + 16 + wb
    x0 = 180 - tot / 2
    s = text(x0, 150 + 10 * (1 - E(p1)), 'Semana 1', fs, 800, CREME, 'start', -0.045, op=cl(p1 * 1.6))
    s += grp(seta(x0 + wa + 8, x0 + wa + 8 + aw, 142, AMARELO_C), 0, 0, op=cl(p2 * 1.6))
    s += text(x0 + wa + aw + 16, 150 + 10 * (1 - E(p2)), 'Semana 14', fs, 800, AMARELO_C, 'start', -0.045, op=cl(p2 * 1.6))
    s += words_line(180, 186, [('Do', CREME), ('zero', CREME), ('aos', CREME), ('5K', AMARELO_C)], 26, 800, -0.045,
                    [seg(v, M['cinco'] - 0.25 + i * 0.1, .3) for i in range(4)])
    # cartão (um pouco mais abaixo, respiro do título)
    c = card(CX, CY, CW, CH, '')
    pm = E(seg(v, M['Semana14'] - 0.05, 0.9))
    n = 1 + 13 * pm
    sem = int(round(n))
    c += text(180, CY + 36, f'Semana {sem} de 14', 21, 800, AZUL, 'middle', -0.04)
    c += trilha14(66, 258, 228, n * E(seg(v, M['Semana'] + 0.1, 0.5)))
    # barra do treino: 1 corre + 2 caminha; vira 5 km correndo
    by, bh = 300, 26
    wc = lerp(76 * E(seg(v, M['um'] - 0.05, 0.45)), 228, pm)
    ww = lerp(152 * E(seg(v, M['caminhando'] - 0.1, 0.45)), 0, pm)
    c += f'<rect x="66" y="{by}" width="228" height="{bh}" rx="9" fill="#EEF1FA" stroke="{NOITE}" stroke-width="2.2"/>'
    if ww > 0.5:
        c += f'<rect x="{66 + wc:.2f}" y="{by}" width="{ww:.2f}" height="{bh}" rx="9" fill="{CAMINHA_FILL}" stroke="{NOITE}" stroke-width="2.2"/>'
    if wc > 0.5:
        c += f'<rect x="66" y="{by}" width="{wc:.2f}" height="{bh}" rx="9" fill="{LARANJA_V}" stroke="{NOITE}" stroke-width="2.2"/>'
    if pm < 0.5:
        c += text(66 + 38, by + 17.5, '1 min', 11.5, 800, BRANCO, 'middle', -0.02, op=E(seg(v, M['minuto'] - 0.1, 0.3)) * (1 - 2 * pm))
        c += text(66 + 76 + 76, by + 17.5, '2 min', 11.5, 800, AZUL, 'middle', -0.02, op=E(seg(v, M['dois'] - 0.1, 0.3)) * (1 - 2 * pm))
    else:
        c += text(180, by + 17.5, '5 km correndo', 12, 800, BRANCO, 'middle', -0.02, op=2 * pm - 1)
    # o corredor do app: anda na semana 1, corre na 14
    modo = 'corre' if (pm > 0.5 or M['correndo'] - 0.1 <= v < M['caminhando'] - 0.1) else 'anda'
    c += art(modo, 180 - 62, 340, 124, 124, t)
    c += f'<path d="M 82 466 L 278 466" stroke="{AZUL}" stroke-width="2.4" stroke-linecap="round" opacity=".35"/>'
    pb = seg(v, M['cá'] - 0.1, 0.4)
    if pb > 0:
        c += grp(badge(0, 0, True, 15, 3), 300, 222, B(pb))
    leg = 'corre 1, caminha 2' if pm < 0.5 else 'corre os 5K'
    c += text(180, 494, leg, 13, 800, AZUL, 'middle', -0.02, op=E(seg(v, M['caminhando'] - 0.1, 0.4)) * abs(2 * pm - 1))
    return s + grp(c, 0, 20)


# ------------------------------------------------------------------ fecho
OPC = ['Corro com música', 'Corro no silêncio']


def opcao(cx, cy, label, p):
    if p <= 0: return ''
    W_, H_ = 236, 44
    s = rrect(-W_ / 2, -H_ / 2, W_, H_, 14, BRANCO, NOITE, 3, (4, 5))
    s += f'<circle cx="{-W_ / 2 + 26}" cy="0" r="9" fill="{BRANCO}" stroke="{NOITE}" stroke-width="2.6"/>'
    s += text(-W_ / 2 + 46, 6.1, label, 17, 800, AZUL, 'start', -0.03)
    return grp(s, cx, cy + 12 * (1 - E(p)), B(p), op=cl(p * 2))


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
    s = logo(180, 96, 38, t=v, t0=FECHO + 0.05)
    s += words_line(180, 262, [('Aperta', CREME), ('o', CREME), ('play', AMARELO_C)], 28, 800, -0.045,
                    [seg(v, M['Aperta'] - 0.12 + i * 0.1, .3) for i in range(3)])
    s += words_line(180, 298, [('e', CREME), ('vai.', AMARELO_C)], 28, 800, -0.045,
                    [seg(v, M['vai'] - 0.25 + i * 0.1, .3) for i in range(2)])
    pq = seg(v, MF['vai'] + 0.15, 0.4)
    s += grp(text(180, 360, 'E você?', 22, 800, CREME, 'middle', -0.045), 0, 10 * (1 - E(pq)), op=cl(pq * 1.6))
    for i, lab in enumerate(OPC):
        s += opcao(180, 398 + i * 54, lab, seg(v, MF['vai'] + 0.35 + 0.15 * i, 0.4))
    tb = MF['vai'] + 0.85
    pb = seg(v, tb, 0.5)
    pulse = 1 + 0.035 * max(0, math.sin((v - tb - 0.6) * 4.2)) if v > tb + 0.6 else 1
    s += grp(botao(), 180, 512, B(pb) * pulse)
    return s


FUN = {'s1': cena1, 's2': cena2, 's3': cena3, 's4': cena4, 's5': cena5, 's6': cena6, 's7': cena7, 'fecho': fecho}
DY = {'s1': 13.5, 's2': 28.3, 's3': 27.0, 's4': -45.0, 's5': -45.0, 's6': 26.0, 's7': 25.0, 'fecho': 5.5}
DY_MINI = -10.0


def mini(op=1.0, dy=0.0):
    if op <= 0: return ''
    return f'<g opacity="{op:.3f}">{logo(180, 78 + DY_MINI + dy, 23, AMARELO_C, CREME, sw=2)}</g>'


def mini_state(v):
    pin = seg(v, CENAS[1][1] + 0.25, 0.45)
    pout = seg(v, FECHO - 0.35, 0.35)
    return cl(pin * 1.5) * (1 - pout), (1 - E(pin)) * -14 - 14 * E(pout)


def frame(t):
    v = k(t)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="1080" height="1920">',
           DEFS, f'<defs>{DEFS_X}</defs>']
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
            out.append(grp(FUN[nome](t, v), 0, DY[nome]))
        elif nome == 's1':
            out.append(grp(FUN[nome](t, v), whip(v, -5, b), DY[nome]))
        else:
            dx = whip(v, a, b)
            if abs(dx) > 400: continue
            out.append(grp(FUN[nome](t, v), dx, DY[nome]))
    out.append('</svg>')
    return ''.join(out)
