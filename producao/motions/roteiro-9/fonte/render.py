"""Motion do roteiro 9: a dor desviada (pontada do lado da barriga), com humor. Laranja e azul.
Cada quadro é função pura do tempo t. Tempos em v = tempo do arquivo da narração (um áudio só, já com CTA)."""
import sys, math
sys.path.insert(0, '/home/user/r9/tools')
from lib import *
import base as Bs
from base import (card, tag, palco, painel, whip, linha_txt, balao_fala, Passada, corredor, chao_corre, bandeira,
                  tenis_icone, _membro, CX, CY, CW, CH, PX, PY, PW, PH, WIPE_C, AZ)
from props import etiqueta
import pecas as P

OFF = 0.25
VOZ_DUR = 66.08
# marcas da narração (v). Estimadas; trocadas pelos tempos reais da transcrição em marcas.json se existir.
M = dict(tenis=0.25, playlist=1.2, km=2.4, nada=4.0, facada=4.9, famosa=7.0, desviada=7.9, quase=9.3,
         causa=12.0, estudada=13.4, comecando=15.2, rapido=16.6, pastel=18.6,
         hora=20.8, diminui=21.6, respira=23.0, aperta=24.6, parar=26.8, cronometrando=28.6,
         evitar=31.0, leve=32.6, sarapatel=33.8, buchada=34.8, torresmo=35.9, litros=36.7, proibido=38.6,
         pesada=40.4, horas=41.6, agua=42.8, garrafa=44.2, devagar=45.6,
         boa=47.6, menos=50.0, dor=51.4, medico=53.6,
         manda=55.4, app=60.0, caminhada=62.0, conversa=63.6, hoje=65.2)
try:
    import json
    M.update(json.load(open('/home/user/r9/aud/marcas.json')))
except FileNotFoundError:
    pass

FECHO = M['manda'] - 0.25
DUR = OFF + VOZ_DUR + 1.7
CENAS = [('s1', -1.0, M['causa'] - 0.25, 'A'), ('s2', M['causa'] - 0.25, M['hora'] - 0.25, 'L'),
         ('s3', M['hora'] - 0.25, M['evitar'] - 0.25, 'A'), ('s4', M['evitar'] - 0.25, M['pesada'] - 0.25, 'L'),
         ('s5', M['pesada'] - 0.25, M['boa'] - 0.25, 'A'), ('s6', M['boa'] - 0.25, FECHO, 'L'),
         ('fecho', FECHO, 999, 'A')]
BTN, BTN_TXT = AMARELO_C, NOITE


def k(t):
    return t - OFF


# ------------------------------------------------------------------ cena 1: tênis novo, playlist, e do nada: facada
def _p1(v):
    return dict(k=1, T=0.66, Lland=32, Lpush=46, lift=46, heel=8, vel=320)


P1 = Passada(-1.5, 14.0, _p1)
SC1, X1, GY1 = 0.60, 168, 478


def cena1(t, v):
    s = ''
    fa = M['facada']
    # título A: 'Tênis novo, / playlist no talo'
    pout = seg(v, fa, 0.18)
    if pout < 1:
        l1 = words_line(180, 128, [('Tênis', CREME), ('novo,', CREME)], 28, 800, -0.045,
                        [seg(v, M['tenis'] - 0.1, .3), seg(v, M['tenis'] + 0.2, .3)])
        l2 = words_line(180, 160, [('playlist', AMARELO_C), ('no', AMARELO_C), ('talo', AMARELO_C)], 28, 800, -0.045,
                        [seg(v, M['playlist'] - 0.1, .3), seg(v, M['playlist'] + 0.15, .3), seg(v, M['playlist'] + 0.3, .3)])
        s += grp(l1 + l2, 0, -20 * E(pout), op=1 - pout)
    # título B: 'A famosa / dor desviada'
    if v > M['famosa'] - 0.3:
        s += title(180, 96, [[('A', CREME), ('famosa', CREME)], [('dor', AMARELO_C), ('desviada', AMARELO_C)]], 32, v,
                   M['famosa'] - 0.15, 0.13)
    # chão e corredor
    vv = min(v, fa)
    shake = 6 * math.sin(v * 70) * (1 - seg(v, fa, 0.5)) if v > fa else 0
    pin = seg(v, -0.2, 0.45)
    chao = chao_corre(40, 320, GY1, P1.dist(vv) * SC1 * 1.0)
    pk = seg(v, M['km'] - 0.35, 0.3)
    if pk > 0:
        # placa 'km 1' passando
        xk = 360 - (P1.dist(vv) - P1.dist(M['km'] - 0.35)) * SC1
        if xk > -60:
            chao += bandeira(xk, GY1, 'km 1', cl(pk * 2))
    g = ''
    if v < fa:
        g += corredor(P1, v, X1, GY1, SC1, gordo=True, cara='feliz')
    else:
        cur = E(seg(v, fa, 0.22))
        g += f'<g transform="translate({X1} {GY1}) scale({SC1})">' + P.parado(
            v, 'dor', True, curva=cur, mao=cur, ofego=seg(v, M['famosa'], 0.6) * 0.8, musica=False,
            tremor=1 - 0.7 * seg(v, fa + 0.4, 1.4)) + '</g>'
    s += grp(chao + g, shake, 0, B(pin), ox=X1, oy=GY1)
    if v > fa:
        s += P.pontada_fx(X1 + 60 * SC1 + shake, GY1 - 112 * SC1, seg(v, fa, 0.25), v, 24)
        s += tag(262, 296, 'AI!', seg(v, fa + 0.05, 0.35), VERMELHO, 18, BRANCO, 1 + 0.05 * math.sin(v * 16))
        fl = 1 - seg(v, fa, 0.22)
        if fl > 0:
            s += f'<rect x="0" y="0" width="{W}" height="{H}" fill="{BRANCO}" opacity="{0.4 * fl:.3f}"/>'
    s += tag(180, 546, 'Quase todo corredor já sentiu', seg(v, M['quase'], 0.45), BRANCO, 13.5, AZUL)
    return s


# ------------------------------------------------------------------ cena 2: a causa ainda é estudada; aparece mais em...
def setas_rapidas(cx, cy, v):
    s = ''
    for i in range(3):
        x = cx - 14 + i * 9 + 2 * math.sin(v * 9 + i)
        s += f'<path d="M {x:.2f} {cy - 8} L {x + 7:.2f} {cy} L {x:.2f} {cy + 8}" fill="none" stroke="{LARANJA}" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>'
    return s


def cena2(t, v):
    s = card(CX, CY, CW, CH, 'A causa exata?')
    s += tag(180, 276, 'ainda em estudo', seg(v, M['estudada'] - 0.2, 0.45), AMARELO_C, 13, NOITE)
    s += text(180, 312, 'Aparece mais em:', 13, 600, AZUL, 'middle', -0.02, op=E(seg(v, M['comecando'] - 0.5, 0.4)))
    rows = [('comecando', 'Iniciante'), ('rapido', 'Saiu rápido demais'), ('pastel', 'Comeu pastel antes')]
    for i, (mk, lab) in enumerate(rows):
        yc = 342 + i * 50
        p = seg(v, M[mk] - 0.15, 0.45)
        if p <= 0: continue
        hl = mk == 'pastel'
        r = rrect(66, yc - 20, 228, 40, 12, '#FFE3D6' if hl and v > M['pastel'] + 0.2 else BOX_AM, NOITE, 2.5, (3, 4))
        if mk == 'comecando':
            r += tenis_icone(90, yc - 1, 0.62)
        elif mk == 'rapido':
            r += setas_rapidas(92, yc, v)
        else:
            r += P.pastel(92, yc + 6, 0.48, seg(v, M['pastel'] + 0.35, 0.25), 1.0, v)
        r += text(122, yc + 5, lab, 14, 800, AZUL, 'start', -0.03)
        s += grp(r, 0, 10 * (1 - E(p)), op=cl(p * 1.6))
    return s


# ------------------------------------------------------------------ cena 3: na hora (o sabichão de amarelo mostra)
def _p3(v):
    f = IO(seg(v, M['diminui'], max(0.8, M['respira'] - M['diminui'])))
    return dict(k=lerp(1, 0.0001, f), T=lerp(0.66, 0.95, f), Lland=lerp(32, 18, f), Lpush=lerp(46, 26, f),
                lift=lerp(46, 22, f), heel=8, vel=lerp(320, 140, f))


P3 = Passada(M['hora'] - 1.5, M['evitar'] + 0.5, _p3)
SC3, X3 = 0.48, 172
PASSOS = ['Diminui o ritmo', 'Respira fundo e devagar', 'Aperta de leve o lugar']


def cena3(t, v):
    s = card(CX, CY, CW, CH, 'Na hora')
    gy = PY + PH - 24
    a = ''
    if v < M['respira']:
        a += chao_corre(PX + 8, PX + PW - 8, gy, P3.dist(v) * SC3)
        a += corredor(P3, v, X3, gy, SC3, cara='firme')
    else:
        a += f'<path d="M {PX + 8} {gy} L {PX + PW - 8} {gy}" stroke="{AZUL}" stroke-width="3" stroke-linecap="round" opacity=".45"/>'
        mao = IO(seg(v, M['aperta'] - 0.1, 0.4))
        if mao > 0:
            pul = 0.5 + 0.5 * math.sin((v - M['aperta']) * 6)
            a += f'<circle cx="{X3 + 30 * SC3:.2f}" cy="{gy - 136 * SC3:.2f}" r="{16 + 4 * pul:.2f}" fill="{AMARELO_C}" opacity="{0.55 * mao:.3f}"/>'
        a += f'<g transform="translate({X3} {gy}) scale({SC3})">' + P.parado(
            v, 'sopro', False, curva=0.10, mao=mao, ofego=0.6, outra='solta') + '</g>'
        q = (v - M['respira']) % 1.7
        a += P.ar(X3 + 46 * SC3, gy - 222 * SC3, q / 1.45, 1.1)
    # cronômetro cortado: ninguém tá cronometrando
    pc = seg(v, M['cronometrando'] - 0.2, 0.45)
    if pc > 0:
        c = Bs.cronometro(0, 0, 21, 0.62, '')
        x_ = E(seg(v, M['cronometrando'] + 0.25, 0.3))
        if x_ > 0:
            c += f'<path d="M -16 -16 L {-16 + 32 * x_:.2f} {-16 + 32 * x_:.2f}" stroke="{VERMELHO}" stroke-width="5" stroke-linecap="round"/>'
            c += f'<path d="M 16 -16 L {16 - 32 * x_:.2f} {-16 + 32 * x_:.2f}" stroke="{VERMELHO}" stroke-width="5" stroke-linecap="round"/>'
        a += grp(c, PX + PW - 40, PY + 42, B(pc))
    s += painel(PX, PY, PW, PH, a, cid='pn3')
    # passo da vez (linha embaixo) e as três bolinhas
    marks = [M['diminui'], M['respira'], M['aperta']]
    i = sum(1 for m in marks if v >= m - 0.15) - 1
    if i >= 0:
        p = seg(v, marks[i] - 0.15, 0.35)
        lab = f'{i + 1}. {PASSOS[i]}'
        s += grp(text(180, CY + CH - 34, lab, 15, 800, AZUL, 'middle', -0.03), 0, 8 * (1 - E(p)), op=cl(p * 1.6))
        for j in range(3):
            on = j <= i
            s += f'<circle cx="{168 + j * 12}" cy="{CY + CH - 17}" r="3.6" fill="{LARANJA if on else "none"}" stroke="{AZUL}" stroke-width="1.8"/>'
    s += tag(180, 560, 'Precisa parar? Pode parar.', seg(v, M['parar'], 0.45), AMARELO_C, 14, NOITE)
    return s


# ------------------------------------------------------------------ cena 4: comida leve... sarapatel, buchada, torresmo, 2 litros: PROIBIDO
def tigela(cx, cy, cor, sc=1.0, extra=''):
    s = (f'<path d="M -24 -4 Q -22 18 0 20 Q 22 18 24 -4 Z" fill="{NOITE}" transform="translate(2 3)"/>'
         f'<ellipse cx="0" cy="-4" rx="24" ry="7" fill="{cor}" stroke="{NOITE}" stroke-width="2.6"/>' + extra +
         f'<path d="M -24 -4 Q -22 18 0 20 Q 22 18 24 -4" fill="{BRANCO}" stroke="{NOITE}" stroke-width="2.6" stroke-linejoin="round"/>'
         f'<path d="M -16 8 Q 0 14 16 8" stroke="{AZUL}" stroke-width="2" fill="none" opacity=".5"/>')
    return f'<g transform="translate({cx:.2f} {cy:.2f}) scale({sc:.3f})">{s}</g>'


def sarapatel(cx, cy, sc=1.0):
    ex = ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#5B2A16" stroke="{NOITE}" stroke-width="1.4"/>'
                 for x, y, r in ((-10, -6, 4), (4, -7, 3.6), (13, -4, 3.2), (-3, -3, 3)))
    return tigela(cx, cy, '#8C3B1C', sc, ex)


def buchada(cx, cy, sc=1.0):
    ex = (f'<ellipse cx="-2" cy="-10" rx="15" ry="9" fill="#C98C5A" stroke="{NOITE}" stroke-width="2"/>'
          f'<path d="M -10 -12 Q -4 -16 2 -12 M 0 -8 Q 6 -12 10 -8" stroke="{NOITE}" stroke-width="1.6" fill="none"/>')
    return tigela(cx, cy, '#B07A44', sc, ex)


def torresmo(cx, cy, sc=1.0):
    s = f'<ellipse cx="2" cy="6" rx="28" ry="8" fill="{NOITE}"/><ellipse cx="0" cy="3" rx="28" ry="8" fill="{BRANCO}" stroke="{NOITE}" stroke-width="2.6"/>'
    for i, (x, y, r) in enumerate(((-12, -2, -12), (2, -5, 8), (14, -1, -4))):
        s += (f'<g transform="translate({x} {y}) rotate({r})"><rect x="-9" y="-5" width="18" height="10" rx="3" fill="#E9B45C" stroke="{NOITE}" stroke-width="2"/>'
              f'<path d="M -9 -1 L 9 -1" stroke="#B5502A" stroke-width="2"/></g>')
    return f'<g transform="translate({cx:.2f} {cy:.2f}) scale({sc:.3f})">{s}</g>'


def refri2l(cx, cy, sc=1.0, nivel=1.0):
    """garrafa PET de 2 litros de refrigerante escuro, sem marca nenhuma."""
    body = 'M -15 -44 Q -15 -54 -7 -60 L -7 -70 L 7 -70 L 7 -60 Q 15 -54 15 -44 L 15 26 Q 15 34 8 34 L -8 34 Q -15 34 -15 26 Z'
    cid = f'rf{int(cx)}{int(cy)}'
    top = lerp(30, -48, nivel)
    s = f'<path d="{body}" fill="{NOITE}" transform="translate(3 4)"/>'
    s += f'<clipPath id="{cid}"><path d="{body}"/></clipPath>'
    s += f'<path d="{body}" fill="#E8F1F8"/>'
    s += f'<rect x="-16" y="{top:.2f}" width="32" height="{36 - top:.2f}" fill="#3A1A0C" clip-path="url(#{cid})"/>'
    s += f'<rect x="-16" y="-24" width="32" height="20" fill="{BRANCO}" clip-path="url(#{cid})"/>'
    s += text(0, -9.5, '2L', 11, 800, AZUL, 'middle', 0)
    s += f'<path d="M -10 -34 L -10 18" stroke="{BRANCO}" stroke-width="3" opacity=".5" stroke-linecap="round"/>'
    s += f'<path d="{body}" fill="none" stroke="{NOITE}" stroke-width="2.6" stroke-linejoin="round"/>'
    s += f'<rect x="-9" y="-78" width="18" height="10" rx="3" fill="{VERMELHO}" stroke="{NOITE}" stroke-width="2.4"/>'
    for i in range(3):
        s += f'<circle cx="{-5 + i * 5}" cy="{-40 + 14 * i}" r="1.6" fill="{BRANCO}" opacity=".7"/>'
    return f'<g transform="translate({cx:.2f} {cy:.2f}) scale({sc:.3f})">{s}</g>'


COMIDAS = [('sarapatel', 'sarapatel'), ('buchada', 'buchada de bode'), ('torresmo', 'torresmo'), ('litros', '2 litros de refri')]


def cena4(t, v):
    s = card(CX, CY, CW, CH, 'Antes de correr')
    s += tag(180, 276, 'comida leve', seg(v, M['leve'] - 0.1, 0.45), AMARELO_C, 14, NOITE)
    s += grp(badge(0, 0, True, 11, 2.6), 256, 276, B(seg(v, M['leve'] + 0.25, 0.4)))
    x0, y0, w0, h0 = PX, 300, PW, 196
    pr = M['proibido']
    sh = 7 * math.sin(v * 60) * (1 - seg(v, pr, 0.45)) if v > pr else 0
    a = f'<rect x="{x0}" y="{y0}" width="{w0}" height="{h0}" fill="#FFE3D6"/>'
    # o cheinho atrás da mesa, comendo sem parar
    cx_, gy = 150, 480
    cara = 'comendo' if v < pr else 'cansado'
    ciclo = (v * 1.9) % 1 if v < pr else 0.0
    up = math.sin(math.pi * ciclo) ** 2
    a += (f'<g transform="translate({cx_} {gy}) scale(0.5)">'
          + P.parado(v, cara, True, curva=0.0, mao=0.0, outra='mesa', musica=False, frente=False, extra=P.braco_garfo(True, up)) + '</g>')
    # mesa
    a += (f'<rect x="{x0 - 4}" y="430" width="{w0 + 8}" height="12" rx="3" fill="#C9773B" stroke="{NOITE}" stroke-width="2.6"/>'
          f'<rect x="{x0 - 4}" y="442" width="{w0 + 8}" height="60" fill="#A85E2A" stroke="{NOITE}" stroke-width="2.6"/>'
          f'<path d="M {x0} 452 L {x0 + w0} 452" stroke="#7E4219" stroke-width="2" opacity=".6"/>')
    # comidas aparecendo
    pos = {'sarapatel': (94, 428, sarapatel), 'buchada': (150, 430, buchada), 'torresmo': (208, 432, torresmo)}
    for key, (x, y, fn) in pos.items():
        p = seg(v, M[key] - 0.1, 0.4)
        if p > 0:
            a += grp(fn(0, 0, 0.9), x, y - 30 * (1 - E(p)), B(p), op=cl(p * 3))
    pl = seg(v, M['litros'] - 0.1, 0.45)
    if pl > 0:
        niv = 1 - 0.35 * seg(v, M['litros'] + 0.6, max(0.5, pr - M['litros'] - 0.6)) if v < pr + 0.1 else 0.65
        a += grp(refri2l(0, 0, 0.9, niv), 266, 400 - 40 * (1 - E(pl)), B(pl), op=cl(pl * 3))
    # vapor e mosquinhas de comida pesada
    if v > M['sarapatel']:
        for i in range(3):
            q = ((v * 0.8 + i / 3) % 1)
            a += (f'<path d="M {88 + i * 8} {402 - 18 * q:.2f} q 4 -5 0 -10 q -4 -5 0 -10" stroke="{BRANCO}" stroke-width="2.4" fill="none" '
                  f'stroke-linecap="round" opacity="{0.8 * math.sin(math.pi * q):.3f}"/>')
    s += painel(x0, y0, w0, h0, grp(a, sh, 0), fill='#FFE3D6', cid='pn4')
    # rótulo da comida da vez
    ks = [kk for kk, _ in COMIDAS if v >= M[kk] - 0.1]
    if ks and v < pr:
        kk = ks[-1]; lab = dict(COMIDAS)[kk]
        p = seg(v, M[kk] - 0.1, 0.3)
        pl_, _ = pill(0, 0, lab, 13, BRANCO, AZUL, 800, 2.5, (3, 4), padx=12, h=28)
        s += grp(pl_, 180, 474, B(p))
    # PROIBIDO!
    s += P.carimbo(180, 392, 'PROIBIDO!', seg(v, pr, 0.22), -9, 30)
    return s


# ------------------------------------------------------------------ cena 5: pra evitar (refeição 2 h antes, goles, começa devagar)
def cena5(t, v):
    s = card(CX, CY, CW, CH, 'Pra evitar')
    rows = ['pesada', 'agua', 'devagar']
    txt = {'pesada': ('Refeição pesada:', 'umas 2 h antes'), 'agua': ('Água em goles', 'pequenos'),
           'devagar': ('Começa o treino', 'devagar')}
    for i, mk in enumerate(rows):
        yc = 298 + i * 72
        p = seg(v, M[mk] - 0.15, 0.45)
        if p <= 0: continue
        r = rrect(62, yc - 29, 236, 58, 14, BOX_AM, NOITE, 2.5, (3, 4))
        if mk == 'pesada':
            r += P.relogio(100, yc, 22, seg(v, M['horas'] - 0.2, 1.4))
        elif mk == 'agua':
            tilt = 0
            if v > M['garrafa']:
                q = seg(v, M['garrafa'], 1.0)
                tilt = 70 * math.sin(math.pi * q) * (1 if q < 1 else 0)
            r += P.garrafa(100, yc + 6, 0.78, tilt, 0.6)
            for j in range(2):
                q = ((v - M['agua']) * 1.2 + j * 0.5) % 1
                r += P.gota(118 + 4 * j, yc - 18 + 22 * q, 0.9, math.sin(math.pi * q))
            if v > M['garrafa'] + 0.15:
                xg = E(seg(v, M['garrafa'] + 0.15, 0.3)) * (1 - seg(v, M['garrafa'] + 1.6, 0.3))
                if xg > 0:
                    r += f'<path d="M 84 {yc - 20} L {84 + 32 * xg:.2f} {yc - 20 + 40 * xg:.2f}" stroke="{VERMELHO}" stroke-width="4" stroke-linecap="round"/>'
        else:
            dx = 6 * ((v - M['devagar']) % 2.0)
            r += P.caracol(96 + dx * 0.4, yc + 10, 0.55, v)
        a, b_ = txt[mk]
        r += text(138, yc - 3, a, 14.5, 800, AZUL, 'start', -0.03)
        r += text(138, yc + 15, b_, 13.5, 600, LARANJA, 'start', -0.02)
        s += grp(r, 0, 10 * (1 - E(p)), op=cl(p * 1.6))
    return s


# ------------------------------------------------------------------ cena 6: com treino aparece cada vez menos; se não passa, médico
BARRAS = [1.0, 0.82, 0.62, 0.44, 0.28, 0.14]


def cena6(t, v):
    s = card(CX, CY, CW, CH, 'Com treino regular')
    a = text(PX + 14, PY + 24, 'pontadas por semana', 11.5, 600, AZUL, 'start', -0.01)
    base_y = PY + PH - 30
    bw, gap = 24, 12
    x_ = PX + (PW - (6 * bw + 5 * gap)) / 2
    for i, h in enumerate(BARRAS):
        p = E(seg(v, M['boa'] + 0.4 + i * (max(1.2, M['menos'] - M['boa']) / 6), 0.45))
        hh = 112 * h * p
        x = x_ + i * (bw + gap)
        if p > 0:
            a += f'<rect x="{x + 2:.2f}" y="{base_y - hh + 3:.2f}" width="{bw}" height="{hh:.2f}" rx="5" fill="{NOITE}"/>'
            a += f'<rect x="{x:.2f}" y="{base_y - hh:.2f}" width="{bw}" height="{hh:.2f}" rx="5" fill="{LARANJA_V}" stroke="{NOITE}" stroke-width="2.4"/>'
        a += text(x + bw / 2, base_y + 17, f'S{i + 1}', 10.5, 700, AZUL, 'middle', 0)
    a += f'<path d="M {PX + 12} {base_y} L {PX + PW - 12} {base_y}" stroke="{AZUL}" stroke-width="2.4" stroke-linecap="round"/>'
    # seta descendo
    pa = E(seg(v, M['menos'] - 0.2, 0.5))
    if pa > 0:
        xa0, ya0, xa1, ya1 = PX + 40, PY + 50, PX + PW - 30, base_y - 40
        xe, ye = lerp(xa0, xa1, pa), lerp(ya0, ya1, pa)
        a += f'<path d="M {xa0} {ya0} L {xe:.2f} {ye:.2f}" stroke="{VERDE}" stroke-width="4" stroke-linecap="round" stroke-dasharray="1 9"/>'
        if pa > 0.95:
            ang = math.degrees(math.atan2(ya1 - ya0, xa1 - xa0))
            a += f'<g transform="translate({xe:.2f} {ye:.2f}) rotate({ang:.2f})"><path d="M -10 -7 L 2 0 L -10 7" fill="none" stroke="{VERDE}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></g>'
    s += painel(PX, PY, PW, PH, a, cid='pn6')
    s += linha_txt(CY + CH - 26, 'Aparece cada vez menos.', v, M['menos'], 15, AZUL)
    # aviso do médico
    pm = seg(v, M['dor'] - 0.1, 0.45)
    if pm > 0:
        b = rrect(48, 532, 264, 66, 18, BRANCO, NOITE, 3, (5, 6))
        b += (f'<circle cx="84" cy="565" r="17" fill="{VERMELHO}" stroke="{NOITE}" stroke-width="2.6"/>'
              f'<path d="M 84 556 L 84 574 M 75 565 L 93 565" stroke="{BRANCO}" stroke-width="5" stroke-linecap="round"/>')
        b += text(112, 560, 'Não passa nem parado?', 14, 800, AZUL, 'start', -0.03)
        b += text(112, 580, 'Procure um médico.', 14, 800, LARANJA, 'start', -0.03, op=E(seg(v, M['medico'] - 0.2, 0.4)))
        s += grp(b, 0, 0, B(pm), ox=180, oy=565)
    return s


# ------------------------------------------------------------------ fecho: manda pro amigo + CTA com a tela do treino no app
def tela_player(sx, sy, sw_, sh_, v, t):
    corre = v >= M['conversa'] - 0.15
    pw = E(seg(v, M['conversa'] - 0.15, 0.4))
    M_ = 14

    def tela(fase):
        bgc, fg = (AMARELO, AZUL) if fase == 'a' else (LARANJA, CREME)
        s = f'<rect x="{sx}" y="{sy}" width="{sw_}" height="{sh_}" fill="{bgc}"/>'
        s += text(sx + M_, sy + 19, 'Treino 1 da semana 1', 7.6, 700, fg, 'start', -0.01)
        s += text(sx + sw_ - M_, sy + 19, 'Encerrar', 7.6, 700, fg, 'end', -0.01)
        n, g = 7, 3
        segw = (sw_ - 2 * M_ - (n - 1) * g) / n
        ativo = 0 if fase == 'a' else 1
        for i in range(n):
            op = 1 if i == ativo else 0.35
            s += f'<rect x="{sx + M_ + i * (segw + g):.2f}" y="{sy + 27}" width="{segw:.2f}" height="5" rx="2.5" fill="{fg}" opacity="{op}"/>'
        nome, desc = ('Aquecimento', 'Caminhada leve.') if fase == 'a' else ('Corre!', 'Leve: dá pra conversar.')
        s += text(sx + M_, sy + 62, nome, 19, 800, fg, 'start', -0.04)
        s += text(sx + M_, sy + 80, desc, 9.5, 600, fg, 'start', -0.01)
        if fase == 'a':
            rest = 300 - max(0, (v - M['app'] - 0.4)) * 1.0
        else:
            rest = 60 - max(0, (v - M['conversa'])) * 1.0
        rest = max(0, rest)
        s += text(sx + M_, sy + 132, f'{int(rest // 60)}:{int(rest % 60):02d}', 34, 800, fg, 'start', -0.04)
        key = 'anda' if fase == 'a' else 'corre'
        s += art(key, sx + sw_ - M_ - 74, sy + 86, 74, 82, t)
        # linha da cadência, como no app
        chips = ['Sem batida', '150', '160', '170']
        cx_ = sx + M_
        for j, c in enumerate(chips):
            wch = tw(c, 7, 700, 0) + 12
            on = j == 0
            s += f'<rect x="{cx_:.2f}" y="{sy + sh_ - 34}" width="{wch:.2f}" height="15" rx="7.5" fill="{fg if on else "none"}" stroke="{fg}" stroke-width="1.3" opacity="{1 if on else 0.7}"/>'
            s += text(cx_ + wch / 2, sy + sh_ - 24, c, 7, 700, bgc if on else fg, 'middle', 0)
            cx_ += wch + 5
        return s
    out = tela('a')
    if pw > 0:
        out += f'<clipPath id="cw"><rect x="{sx}" y="{sy}" width="{sw_ * pw:.2f}" height="{sh_}"/></clipPath><g clip-path="url(#cw)">{tela("b")}</g>'
    return out


def celular(cx, cy, sc, t, v):
    if sc <= 0.001: return ''
    W_, H_ = 222, 236
    x0, y0 = -W_ / 2, -H_ / 2
    BZ = 4.5
    s = rrect(x0, y0, W_, H_, 28, '#10183A', NOITE, 2, (5, 6))
    sx, sy, sw_, sh_ = x0 + BZ, y0 + BZ, W_ - 2 * BZ, H_ - 2 * BZ
    s += f'<clipPath id="cel"><rect x="{sx}" y="{sy}" width="{sw_}" height="{sh_}" rx="24"/></clipPath>'
    s += f'<g clip-path="url(#cel)">{tela_player(sx, sy, sw_, sh_, v, t)}</g>'
    return grp(s, cx, cy, sc)


def fecho(t, v):
    s = logo(180, 96, 38, t=v, t0=FECHO + 0.05)
    ap = M['app']
    # parte A: manda pra quem sempre sente isso
    pa = seg(v, FECHO + 0.3, 0.5)
    pao = seg(v, ap - 0.35, 0.3)
    if pa > 0 and pao < 1:
        a = ''
        gy = 452
        a += f'<g transform="translate(180 {gy}) scale(0.5)">' + P.parado(v, 'dor', True, curva=0.8, mao=1, ofego=0.7, musica=False) + '</g>'
        a += P.pontada_fx(180 + 30, gy - 56, 1, v, 15)
        a += title(180, 474, [[('Manda', CREME), ('pra', CREME), ('quem', CREME)], [('sempre', AMARELO_C), ('sente', AMARELO_C), ('isso.', AMARELO_C)]],
                   22, v, FECHO + 0.6, 0.09, lh=1.2)
        ps = seg(v, M['manda'] + 1.6, 0.45)
        if ps > 0:
            lw_ = tw('Manda pro amigo', 14, 800, -0.02)
            ww = lw_ + 32 + 26
            pl_ = rrect(-ww / 2, -17, ww, 34, 17, BRANCO, NOITE, 2.5, (3, 4))
            pl_ += text(-ww / 2 + 16, 14 * 0.36, 'Manda pro amigo', 14, 800, AZUL, 'start', -0.02)
            pl_ += P.seta_envio(ww / 2 - 22 + 2 * math.sin(v * 6), -1, 0.95)
            a += grp(pl_, 180, 576, B(ps))
        s += grp(a, 0, 14 * E(pao), B(pa) * (1 - 0.15 * E(pao)), op=1 - pao, ox=180, oy=470)
    # parte B: CTA do app
    pcel = seg(v, ap - 0.1, 0.5)
    s += celular(180, 358, 0.95 * B(pcel), t, v)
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
    s += grp(bt, 180, 522, B(pb) * pulse)
    return s


FUN = {'s1': cena1, 's2': cena2, 's3': cena3, 's4': cena4, 's5': cena5, 's6': cena6, 'fecho': fecho}


def mini(op=1.0, dy=0.0):
    if op <= 0: return ''
    return f'<g opacity="{op:.3f}">{logo(180, 96 + dy, 23, AMARELO_C, sw=2)}</g>'


def mini_state(v):
    pin = seg(v, M['causa'] - 0.4, 0.45)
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
