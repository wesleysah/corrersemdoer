"""Motion roteiro 10: 'O joelho começa no quadril'. Paleta azul royal e rosa (cores do app), chapadas.
Cada quadro é função pura do tempo t. Tempos em v = tempo do arquivo da narração (um áudio só, já com CTA)."""
import sys, math, json, os
sys.path.insert(0, '/home/user/r10/tools')
from lib import *
import base as Bs
import pecas as P
from base import (painel, whip, Passada, corredor, chao_corre, _membro, _tenis, AZ, AMA, SHORT, SOLA, balao_fala)

Bs.etiqueta = lambda *a, **kw: ''
P.etiqueta = lambda *a, **kw: ''
_cara_orig = P.cara_extra


def _cara(cara):
    if cara == 'duvida':
        return (f'<circle cx="-15" cy="-238" r="5" fill="{AZ}"/><circle cx="15" cy="-238" r="5" fill="{AZ}"/>'
                f'<path d="M -24 -253 L -8 -251" stroke="{AZ}" stroke-width="4" stroke-linecap="round"/>'
                f'<path d="M 8 -256 Q 16 -265 24 -257" stroke="{AZ}" stroke-width="4" fill="none" stroke-linecap="round"/>'
                f'<path d="M -11 -217 Q -5 -222 1 -217 Q 7 -212 12 -217" stroke="{AZ}" stroke-width="4.2" fill="none" stroke-linecap="round"/>')
    if cara == 'bravo':   # desconfiado, culpando o joelho
        return (f'<path d="M -24 -249 L -8 -243" stroke="{AZ}" stroke-width="4.4" stroke-linecap="round"/>'
                f'<path d="M 8 -243 L 24 -249" stroke="{AZ}" stroke-width="4.4" stroke-linecap="round"/>'
                f'<circle cx="-15" cy="-236" r="4.6" fill="{AZ}"/><circle cx="15" cy="-236" r="4.6" fill="{AZ}"/>'
                f'<path d="M -10 -216 Q 0 -221 10 -216" stroke="{AZ}" stroke-width="4.4" fill="none" stroke-linecap="round"/>')
    if cara == 'surpresa':
        return (f'<circle cx="-15" cy="-238" r="5.4" fill="{AZ}"/><circle cx="15" cy="-238" r="5.4" fill="{AZ}"/>'
                f'<path d="M -24 -254 Q -15 -260 -6 -254 M 6 -254 Q 15 -260 24 -254" stroke="{AZ}" stroke-width="4" fill="none" stroke-linecap="round"/>'
                f'<ellipse cx="0" cy="-217" rx="6" ry="7.5" fill="{AZ}"/>')
    return _cara_orig(cara)


P.cara_extra = _cara

OFF = 0.25
WORDS = json.load(open(os.environ.get('WORDS', '/home/user/r10/aud/words.json')))


def w_(txt, n=1):
    k = 0
    for t_, a, b in WORDS:
        if t_.strip('.,:?!…').lower() == txt.lower():
            k += 1
            if k == n: return a
    raise KeyError(txt)


M = dict(muita=w_('Muita'), joelho=w_('joelho'), culpando=w_('culpando'), mas=w_('Mas'), andar=w_('andar'), quadril=w_('quadril'),
         musculos=w_('músculos'), controlam=w_('controlam'), quando=w_('Quando'), fracos=w_('fracos'), gira=w_('gira'),
         folga=w_('folga'), rede=w_('rede'),
         ai=w_('Aí'), patela=w_('patela'), milhares=w_('Milhares'), quem=w_('quem'), eu=w_('Eu'),
         com=w_('Com'), mesma=w_('mesma'), carga=w_('carga'), trabalho=w_('Trabalho'),
         dois=w_('Dois'), ostra=w_('ostra'), ponte=w_('ponte'), alguns=w_('Alguns'), duas=w_('duas'), bora=w_('Bora'),
         se=w_('Se', 2), profissional=w_('profissional'),
         no_app=w_('No'), app=w_('app'), fortalecimento=w_('fortalecimento'), comeca=w_('Começa'), ritmo=w_('ritmo'))
FIM = WORDS[-1][2]

CENAS = [('s1', -1.0, M['musculos'] - 0.2, 'L'), ('s2', M['musculos'] - 0.2, M['ai'] - 0.2, 'A'),
         ('s3', M['ai'] - 0.2, M['com'] - 0.2, 'L'), ('s4', M['com'] - 0.2, M['dois'] - 0.2, 'A'),
         ('s5', M['dois'] - 0.2, M['se'] - 0.2, 'L'), ('s6', M['se'] - 0.2, M['no_app'] - 0.2, 'A'),
         ('fecho', M['no_app'] - 0.2, 999, 'L')]
FECHO = CENAS[-1][1]
DUR = OFF + FIM + 3.0
WIPE_C = (180, 352)
DY = -21.0
DY1 = 4.0
DYF = 0.0
ROYAL, ROSA, TINTA = '#2F6BEA', '#FF8FA3', '#14296F'
BOX_AZ, BOX_RS2 = '#E6EEFF', '#FFE6EC'
MUSC = '#FF6F8C'      # músculo do lado do quadril, forte
MUSC_F = '#F3D3DA'    # músculo fraco
BTN, BTN_TXT = ROYAL, BRANCO


def bg(kind):
    return f'<rect x="-10" y="-10" width="{W + 20}" height="{H + 20}" fill="{ROYAL if kind == "A" else ROSA}"/>'


def k(t):
    return t - OFF


def troca(v, t_out, d=0.25):
    return 1 - seg(v, t_out - d, d)


def pill_dot(cx, cy, label, size, dot, p, fill=BRANCO, color=AZUL):
    if p <= 0: return ''
    r = size * 0.42 if dot else -4
    lw = tw(label, size, 800, -0.02)
    padx = size * 0.95
    ww = lw + 2 * padx + r * 2 + 8
    hh = size * 2.2
    x, y = -ww / 2, -hh / 2
    s = rrect(x, y, ww, hh, hh / 2, fill, NOITE, 3, (4, 5))
    if dot:
        s += f'<circle cx="{x + padx + r:.2f}" cy="0" r="{r:.2f}" fill="{dot}" stroke="{NOITE}" stroke-width="2.4"/>'
    s += text(x + padx + 2 * r + 8, size * 0.36, label, size, 800, color, 'start', -0.02)
    return grp(s, cx, cy, B(p))


def cartao(titulo, v, x=46, y=208, w=268, h=306, size=22, cor=AZUL):
    s = rrect(x, y, w, h, 22, BRANCO, NOITE, 3, (6, 7))
    s += text(180, y + 36, titulo, size, 800, cor, 'middle', -0.04)
    return s


def linhas(y0, lst, v, t0, size=15, lh=20, op=1.0, step=0.12):
    out = ''
    for i, ln in enumerate(lst):
        p = seg(v, t0 + i * step, 0.35)
        if p <= 0: continue
        out += text(180, y0 + i * lh + 8 * (1 - E(p)), ln, size, 600, AZUL, 'middle', -0.02, op=cl(p * 1.6) * op)
    return out


def zz(cx, cy, v, op=1.0, col=AZUL):
    s = ''
    for i in range(3):
        a = ((v * 0.7) + i / 3) % 1
        o = cl(a / 0.15) * cl((1 - a) / 0.3) * op
        if o <= 0: continue
        s += text(cx + 10 * a + i * 7, cy - 26 * a - i * 9, 'z', 10 + 4 * i, 800, col, 'middle', 0, op=o)
    return s


def seta_curva(x0, y0, x1, y1, bend, p, col=NOITE, sw=3.2):
    """seta curva que se desenha (p 0..1)."""
    if p <= 0: return ''
    mx, my = (x0 + x1) / 2 + bend, (y0 + y1) / 2
    n = 24
    pts = []
    for i in range(n + 1):
        u = i / n * E(p)
        x = (1 - u) ** 2 * x0 + 2 * (1 - u) * u * mx + u ** 2 * x1
        y = (1 - u) ** 2 * y0 + 2 * (1 - u) * u * my + u ** 2 * y1
        pts.append((x, y))
    d = 'M ' + ' L '.join(f'{x:.2f} {y:.2f}' for x, y in pts)
    s = f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round"/>'
    (xa, ya), (xb, yb) = pts[-2], pts[-1]
    ang = math.atan2(yb - ya, xb - xa)
    for da in (2.5, -2.5):
        s += (f'<path d="M {xb:.2f} {yb:.2f} L {xb - 9 * math.cos(ang + da / 6):.2f} {yb - 9 * math.sin(ang + da / 6):.2f}" '
              f'stroke="{col}" stroke-width="{sw}" stroke-linecap="round"/>')
    return s


# ------------------------------------------------------------------ pernas de frente (diagrama)
def pernas(cx, top, sc, valgo=0.0, forca=1.0, v=0.0, guia=0.0, pat=0.0, zzz=0.0, gira=0.0):
    """par de pernas visto de frente. valgo 0..1: joelhos entram. forca 0..1: músculo do lado do quadril.
    guia: linhas quadril-joelho-pé. pat: patela sai do eixo. gira: setinhas de rotação da coxa."""
    hx, hy, ky, ay = 30, 26, 92, 152
    s = f'<ellipse cx="0" cy="{ay + 14}" rx="74" ry="7" fill="{AZ}" opacity="0.12"/>'
    for sg in (-1, 1):
        kx = sg * (hx - 21 * valgo)
        ax_ = sg * (hx + 3 * valgo)
        cor = '#E3A77C' if sg < 0 else PELE
        s += _membro([(sg * hx, hy), (kx, ky), (ax_, ay)], cor, 30, 22)
        # pé de frente (tênis)
        s += (f'<g transform="translate({ax_ + sg * 4:.2f} {ay + 6}) scale({sg} 1)">'
              f'<path d="M -12 -6 Q -14 8 0 9 L 14 9 Q 22 8 20 -1 Q 16 -9 4 -9 Z" fill="#FFFDF8" stroke="{AZ}" stroke-width="3.6" stroke-linejoin="round"/>'
              f'<path d="M -11 5 L 20 5" stroke="{SOLA}" stroke-width="3.4"/></g>')
        # patela
        px_ = kx + sg * 0 - sg * 7 * pat
        s += f'<ellipse cx="{px_:.2f}" cy="{ky:.2f}" rx="7" ry="8.5" fill="{BRANCO}" stroke="{AZ}" stroke-width="2.8"/>'
        if gira > 0:
            # setinha curva na coxa: girando pra dentro
            gx, gy = sg * (hx - 8 * valgo) , (hy + ky) / 2
            s += grp(seta_curva(gx + sg * 18, gy - 8, gx - sg * 14, gy + 10, 0, gira, col=VERMELHO, sw=3), op=cl(gira * 2))
    # short
    s += (f'<path d="M -50 -6 L 50 -6 L 54 38 L 8 40 L 0 26 L -8 40 L -54 38 Z" fill="{SHORT}" stroke="{AZ}" stroke-width="3.6" stroke-linejoin="round"/>'
          f'<rect x="-50" y="-12" width="100" height="10" rx="4" fill="{AZUL}" stroke="{AZ}" stroke-width="3"/>')
    for sg in (-1, 1):
        mf = forca
        col = MUSC if mf > 0.5 else MUSC_F
        mx = sg * (hx + 24)
        s += (f'<ellipse cx="{mx:.2f}" cy="{hy - 2:.2f}" rx="{8 + 4 * mf:.2f}" ry="{16 + 4 * mf:.2f}" fill="{col}" stroke="{AZ}" stroke-width="3" '
              f'transform="rotate({sg * -12} {mx:.2f} {hy - 2:.2f})"/>')
        if mf > 0.5:
            s += f'<path d="M {mx - sg * 2:.2f} {hy - 12:.2f} Q {mx + sg * 4:.2f} {hy - 2:.2f} {mx - sg * 2:.2f} {hy + 8:.2f}" stroke="{AZ}" stroke-width="2" fill="none" stroke-linecap="round"/>'
    if guia > 0:
        for sg in (-1, 1):
            x = sg * hx
            s += (f'<path d="M {x} {hy - 8} L {x} {hy - 8 + (ay + 12 - hy) * E(guia):.2f}" stroke="{VERDE}" stroke-width="3" '
                  f'stroke-dasharray="6 5" stroke-linecap="round"/>')
    if zzz > 0:
        s += zz(hx + 34, hy - 18, v, op=zzz)
    return grp(s, cx, top, sc)


# ------------------------------------------------------------------ cena 1
SC1, X1, GY1 = 0.8, 162, 540


def lupa(x, y, p, v):
    if p <= 0: return ''
    s = (f'<path d="M 12 12 L 30 30" stroke="{NOITE}" stroke-width="7" stroke-linecap="round"/>'
         f'<circle cx="0" cy="0" r="17" fill="#DDEBFF" fill-opacity="0.55" stroke="{NOITE}" stroke-width="4"/>'
         f'<path d="M -9 -6 Q -6 -11 0 -12" stroke="{BRANCO}" stroke-width="3" fill="none" stroke-linecap="round"/>')
    dx = 3 * math.sin(v * 3.1)
    return grp(s, x + dx, y, B(p), rot=-10 * (1 - E(p)))


def cena1(t, v):
    s = ''
    # título
    s += title(180, 100, [[('O', TINTA), ('joelho', TINTA), ('começa', TINTA)], [('no', TINTA), ('quadril', AZUL)]], 32, v, -0.25, 0.09)
    pin = seg(v, -0.3, 0.45)
    cara = 'duvida'
    if v > M['culpando'] - 0.2: cara = 'bravo'
    if v > M['andar'] - 0.25: cara = 'surpresa'
    body = P.parado(v, cara=cara, gordo=True, curva=0.3, mao=0.0, outra='joelho', musica=False)
    g = f'<g transform="translate({X1} {GY1}) scale({SC1})">{body}</g>'
    s += grp(g, 0, 0, B(pin), ox=X1, oy=GY1)
    kx, ky = X1 + 22 * SC1, GY1 - 60 * SC1
    hpx, hpy = X1 + 44 * SC1, GY1 - 100 * SC1
    # lupa no joelho (culpando o joelho)
    pl = seg(v, M['culpando'] - 0.25, 0.4)
    po = seg(v, M['andar'] - 0.3, 0.3)
    s += grp(lupa(kx + 44, ky - 4, pl, v), op=1 - po)
    if pl > 0 and po < 1:
        s += grp(pill_dot(180, 262, 'Culpado?', 16, VERMELHO, pl), 0, -10 * E(po), op=1 - po)
    # um andar acima: seta do joelho pro quadril
    pa = seg(v, M['andar'] - 0.15, 0.55)
    if pa > 0:
        s += seta_curva(kx + 22, ky + 4, hpx + 18, hpy - 2, 46, pa, col=NOITE, sw=3.6)
        s += pill_dot(180, 262, 'Um andar acima', 16, None, seg(v, M['andar'] + 0.05, 0.4))
        pq = seg(v, M['quadril'] - 0.1, 0.4)
        if pq > 0:
            rr = 11 + 2 * math.sin(v * 5)
            s += f'<circle cx="{hpx:.2f}" cy="{hpy:.2f}" r="{rr * B(pq):.2f}" fill="none" stroke="{AMARELO_C}" stroke-width="5"/>'
            s += f'<circle cx="{hpx:.2f}" cy="{hpy:.2f}" r="{rr * B(pq) + 3:.2f}" fill="none" stroke="{NOITE}" stroke-width="1.8"/>'
    return s


# ------------------------------------------------------------------ cenas 2 a 4: pernas de frente
PX_, PY_, PW_, PH_ = 62, 258, 236, 150
LX, LT, LS = 180, 274, 0.72


def rede(v, p):
    """quadril de folga deitado na rede: a bacia com cara de sono."""
    if p <= 0: return ''
    sw_ = math.sin(v * 1.6) * 4
    s = (f'<path d="M 92 300 L 92 396 M 268 300 L 268 396" stroke="{AZ}" stroke-width="5" stroke-linecap="round"/>'
         f'<path d="M 92 312 Q 180 {372 + sw_:.2f} 268 312" stroke="{AZ}" stroke-width="3" fill="none"/>'
         f'<path d="M 92 312 Q 180 {390 + sw_:.2f} 268 312 Z" fill="{AMARELO_C}" stroke="{AZ}" stroke-width="3.4" stroke-linejoin="round"/>'
         f'<path d="M 120 322 Q 180 {362 + sw_:.2f} 240 322" stroke="{LARANJA_V}" stroke-width="3" fill="none" stroke-dasharray="7 6"/>')
    # bacia (quadril) deitada
    by = 338 + sw_ * 0.8
    bac = (f'<path d="M -36 -14 Q -40 14 -14 18 Q 0 10 14 18 Q 40 14 36 -14 Q 18 -4 0 -6 Q -18 -4 -36 -14 Z" '
           f'fill="{BRANCO}" stroke="{AZ}" stroke-width="3.4" stroke-linejoin="round"/>'
           f'<path d="M -16 2 Q -11 6 -6 2 M 6 2 Q 11 6 16 2" stroke="{AZ}" stroke-width="2.8" fill="none" stroke-linecap="round"/>'
           f'<circle cx="0" cy="11" r="2.6" fill="{AZ}"/>')
    s += f'<g transform="translate(180 {by:.2f}) rotate(-6)">{bac}</g>'
    s += text(180, 298, 'quadril', 12, 800, AZUL, 'middle', -0.02)
    s += zz(214, 330, v)
    return grp(s, 0, 14 * (1 - E(p)), op=cl(p * 2))


def cena2(t, v):
    s = cartao('Lado do quadril', v)
    fr = seg(v, M['fracos'] - 0.05, 0.6)
    gi = seg(v, M['gira'] - 0.1, 0.7)
    pr = seg(v, M['folga'] - 0.35, 0.4)
    inner = f'<rect x="{PX_}" y="{PY_}" width="{PW_}" height="{PH_}" fill="{BOX_AZ}"/>'
    if pr < 1:
        pul = 1 + 0.06 * math.sin(v * 6) * seg(v, M['controlam'] - 0.1, 0.3) * (1 - fr)
        inner += grp(pernas(LX, LT, LS, valgo=0.55 * E(gi), forca=1 - E(fr), v=v, gira=gi * (1 - seg(v, M['gira'] + 1.4, 0.3)), zzz=fr * 0.0),
                     0, 0, pul, ox=LX, oy=LT + 20, op=1 - pr)
    inner += rede(v, pr)
    s += painel(PX_, PY_, PW_, PH_, inner, BOX_AZ, cid='p2')
    o1 = troca(v, M['quando'] - 0.05)
    s += linhas(446, ['Eles controlam a coxa.'], v, M['controlam'] - 0.2, op=o1)
    s += linhas(440, ['Fracos, a coxa gira', 'pra dentro a cada passo.'], v, M['quando'] + 0.1, step=0.7)
    s += pill_dot(180, 568, 'Quadril de folga', 15, AMARELO_C, seg(v, M['folga'] - 0.15, 0.45))
    return s


def joelho_hora_extra(v, p):
    if p <= 0: return ''
    s = art('joelhoDor', 92, 266, 104, 140, v)
    # balão "Eu, né."
    pb = seg(v, M['eu'] - 0.1, 0.35)
    if pb > 0:
        s += balao_fala(196, 278, 92, 44, (182, 330), text(242, 306, 'Eu, né.', 17, 800, AZUL, 'middle', -0.03), sc=B(pb), ox=230, oy=322)
    # relógio de hora extra
    ang = v * 220
    rel = (f'<circle cx="0" cy="0" r="15" fill="{BRANCO}" stroke="{AZ}" stroke-width="3"/>'
           f'<path d="M 0 0 L 0 -10" stroke="{AZ}" stroke-width="2.6" stroke-linecap="round" transform="rotate({ang:.1f})"/>'
           f'<path d="M 0 0 L 7 0" stroke="{AZ}" stroke-width="2.6" stroke-linecap="round" transform="rotate({ang / 12:.1f})"/>')
    s += grp(rel, 250, 372, B(seg(v, M['quem'] + 0.2, 0.35)))
    return grp(s, 0, 12 * (1 - E(p)), op=cl(p * 2))


def cena3(t, v):
    s = cartao('Fora do eixo', v, cor=AZUL)
    pj = seg(v, M['quem'] - 0.3, 0.4)
    inner = f'<rect x="{PX_}" y="{PY_}" width="{PW_}" height="{PH_}" fill="{BOX_RS2}"/>'
    if pj < 1:
        va = 0.55 + 0.45 * E(seg(v, M['ai'], 0.5))
        sh = math.sin(v * 9) * 1.2 * seg(v, M['milhares'] - 0.1, 0.3)
        g = pernas(LX + sh, LT, LS, valgo=va, forca=0.0, v=v, pat=E(seg(v, M['patela'] - 0.05, 0.4)))
        # X vermelho nos joelhos
        bx = seg(v, M['patela'] + 0.2, 0.35)
        if bx > 0:
            g += grp(badge(254, 330, False, r=15), 0, 0, B(bx), ox=254, oy=330)
        inner += grp(g, op=1 - pj)
    inner += joelho_hora_extra(v, pj)
    s += painel(PX_, PY_, PW_, PH_, inner, BOX_RS2, cid='p3')
    o1 = troca(v, M['milhares'] - 0.05)
    s += linhas(440, ['O joelho entra pra dentro', 'e a patela sai do eixo.'], v, M['ai'] - 0.05, op=o1, step=0.8)
    pm = seg(v, M['milhares'] - 0.1, 0.35)
    if pm > 0:
        s += grp(text(180, 456, 'Milhares de vezes', 21, 800, VERMELHO, 'middle', -0.03) +
                 text(180, 478, 'por corrida', 14, 600, AZUL, 'middle', -0.02), 0, 8 * (1 - E(pm)), op=cl(pm * 1.6))
    s += pill_dot(180, 568, 'Hora extra pro joelho', 15, VERMELHO, seg(v, M['quem'] - 0.1, 0.45))
    return s


def _pS(v):
    return dict(k=1, T=0.62, Lland=36, Lpush=50, lift=44, heel=8, vel=360)


PS = Passada(M['com'] - 1.0, M['dois'] + 0.5, _pS)


def cena4(t, v):
    s = cartao('Quadril forte', v)
    pt = seg(v, M['trabalho'] - 0.3, 0.4)
    inner = f'<rect x="{PX_}" y="{PY_}" width="{PW_}" height="{PH_}" fill="{BOX_AZ}"/>'
    if pt < 1:
        f = E(seg(v, M['com'] + 0.1, 0.6))
        g = pernas(LX, LT, LS, valgo=0.8 * (1 - f), forca=f, v=v, guia=seg(v, M['mesma'] - 0.15, 0.5))
        ok = seg(v, M['mesma'] + 0.3, 0.35)
        if ok > 0:
            g += grp(badge(254, 330, True, r=15), 0, 0, B(ok), ox=254, oy=330)
        inner += grp(g, op=1 - pt)
    if pt > 0:
        g = chao_corre(80, 280, 392, PS.dist(v) * 0.4, col=AZUL)
        g += corredor(PS, v, 160, 392, 0.40, gordo=False, cara='feliz')
        g += grp(badge(250, 318, True, r=15), 0, 0, B(seg(v, M['trabalho'] + 0.2, 0.35)), ox=250, oy=318)
        inner += grp(g, op=cl(pt * 2))
    s += painel(PX_, PY_, PW_, PH_, inner, BOX_AZ, cid='p4')
    s += linhas(440, ['Joelho e pé na mesma linha,', 'e a carga se distribui.'], v, M['com'] + 0.2, step=1.3)
    s += pill_dot(180, 568, 'Trabalho em equipe!', 15, VERDE, seg(v, M['trabalho'] - 0.1, 0.45))
    return s


# ------------------------------------------------------------------ cena 5: os dois exercícios (arte do app)
def ex_linha(y, key, nome, sub, p, v, hi=0.0):
    if p <= 0: return ''
    s = f'<rect x="64" y="{y}" width="232" height="92" rx="16" fill="{BOX_AZ}" stroke="{AZUL}" stroke-width="2.2"/>'
    if hi > 0:
        s += f'<rect x="64" y="{y}" width="232" height="92" rx="16" fill="none" stroke="{AMARELO_C}" stroke-width="{4 * hi:.2f}"/>'
    s += art(key, 70, y + 12, 118, 68, v)
    s += text(194, y + 42, nome, 16, 800, AZUL, 'start', -0.03)
    s += text(194, y + 62, sub, 12, 600, '#34479A', 'start', -0.01)
    return grp(s, 16 * (1 - E(p)), 0, op=cl(p * 2))


def cena5(t, v):
    s = cartao('Dois exercícios', v)
    s += ex_linha(262, 'ex_ostra', 'Ostra', 'deitado de lado', seg(v, M['ostra'] - 0.2, 0.4), v, hi=seg(v, M['ostra'], 0.3) * troca(v, M['ponte'] - 0.1))
    s += ex_linha(366, 'ex_ponte', 'Ponte', 'de glúteo', seg(v, M['ponte'] - 0.2, 0.4), v, hi=seg(v, M['ponte'], 0.3) * troca(v, M['alguns']))
    s += linhas(482, ['Alguns minutos, 2 ou 3x por semana.'], v, M['alguns'] - 0.1, size=13)
    s += pill_dot(180, 568, 'Bora acordar esse quadril!', 15, AMARELO_C, seg(v, M['bora'] - 0.1, 0.45))
    return s


# ------------------------------------------------------------------ cena 6: procura um profissional
def prancheta(cx, cy, p):
    if p <= 0: return ''
    s = (f'<rect x="-30" y="-36" width="60" height="76" rx="8" fill="{NOITE}" transform="translate(4 5)"/>'
         f'<rect x="-30" y="-36" width="60" height="76" rx="8" fill="{BRANCO}" stroke="{NOITE}" stroke-width="3"/>'
         f'<rect x="-14" y="-44" width="28" height="14" rx="5" fill="{ROYAL}" stroke="{NOITE}" stroke-width="3"/>'
         f'<path d="M -18 -12 L 18 -12 M -18 2 L 18 2 M -18 16 L 6 16" stroke="{AZUL}" stroke-width="3.4" stroke-linecap="round"/>')
    s += grp(badge(26, 34, True, r=13), 0, 0, B(seg(p, 0.5, 0.5)), ox=26, oy=34)
    return grp(s, cx, cy, B(p))


def cena6(t, v):
    s = cartao('Não melhorou?', v, size=24)
    s += prancheta(180, 320, seg(v, M['se'] + 0.1, 0.45))
    s += linhas(414, ['Procura um profissional', 'pra avaliar.'], v, M['profissional'] - 0.4, size=18, lh=24, step=0.3)
    return s


# ------------------------------------------------------------------ fecho: logo, tela real do app, botão pequeno
APP = sorted(os.listdir('/home/user/r10/app/forca'))
APP_FPS = 30
SCR_W = 140
SCR_H = SCR_W * 910 / 420


def celular_app(cx, top, v, t0):
    BZ = 4.5
    Wc, Hc = SCR_W + 2 * BZ, SCR_H + 2 * BZ
    x0 = cx - Wc / 2
    i = int(cl((v - t0) * APP_FPS, 0, len(APP) - 1))
    s = rrect(x0, top, Wc, Hc, 24, '#10183A', NOITE, 2, (5, 6))
    sx, sy = x0 + BZ, top + BZ
    s += f'<clipPath id="cel"><rect x="{sx}" y="{sy}" width="{SCR_W}" height="{SCR_H:.2f}" rx="20"/></clipPath>'
    s += (f'<g clip-path="url(#cel)"><image href="/home/user/r10/app/forca/{APP[i]}" x="{sx}" y="{sy}" width="{SCR_W}" height="{SCR_H:.2f}" '
          f'preserveAspectRatio="none"/></g>')
    return s, Hc


LOGO_FS = 30
F_TOP = 0.0


def fecho(t, v):
    lh = logo_h(LOGO_FS)
    _, hc = celular_app(180, 0, v, 0)
    total = lh + 18 + hc + 20 + 34
    y0 = (H - total) / 2
    s = logo(180, y0, LOGO_FS, AZUL, TINTA, t=v, t0=FECHO + 0.05)
    pc = seg(v, M['app'] - 0.2, 0.5)
    ctop = y0 + lh + 18
    cel, _ = celular_app(180, ctop, v, M['app'] + 0.2)
    s += grp(cel, 0, 0, B(pc), ox=180, oy=ctop + hc / 2)
    fsb = 14
    lw = tw('Começar hoje', fsb, 800, -0.02)
    aw = 12
    bw_ = lw + 8 + aw + 36
    bt = rrect(-bw_ / 2, -17, bw_, 34, 17, BTN, NOITE, 2.5, (3, 4))
    x0 = -bw_ / 2 + 18
    bt += text(x0, 5.0, 'Começar hoje', fsb, 800, BTN_TXT, 'start', -0.02)
    ax_ = x0 + lw + 8
    bt += (f'<path d="M {ax_:.2f} 0 L {ax_ + aw:.2f} 0 M {ax_ + aw - 4.5:.2f} -4.5 L {ax_ + aw:.2f} 0 L {ax_ + aw - 4.5:.2f} 4.5" '
           f'fill="none" stroke="{BTN_TXT}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>')
    tb = M['comeca'] - 0.1
    pb = seg(v, tb, 0.5)
    pulse = 1 + 0.035 * max(0, math.sin((v - tb - 0.6) * 4.2)) if v > tb + 0.6 else 1
    if pb > 0:
        s += grp(bt, 180, ctop + hc + 20 + 17, B(pb) * pulse)
    return s


FUN = {'s1': cena1, 's2': cena2, 's3': cena3, 's4': cena4, 's5': cena5, 's6': cena6, 'fecho': fecho}


def mini(op=1.0, dy=0.0, kind='A'):
    if op <= 0: return ''
    cb, ca = (AMARELO_C, CREME) if kind == 'A' else (AZUL, TINTA)
    return f'<g opacity="{op:.3f}">{logo(180, 96 + dy, 23, cb, ca, sw=2)}</g>'


def mini_state(v):
    pin = seg(v, M['musculos'] + 0.05, 0.4)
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
    out.append(mini(mop, mdy + DY, prev))
    if prev != kind:
        p = E(seg(v, CENAS[cur][1] - 0.15, 0.6))
        out.append(f'<clipPath id="wp"><circle cx="{WIPE_C[0]}" cy="{WIPE_C[1]}" r="{430 * p:.2f}"/></clipPath>')
        out.append(f'<g clip-path="url(#wp)">{bg(kind)}{mini(mop, mdy + DY, kind)}</g>')
    for nome, a, b, _ in CENAS:
        if v < a - 0.3 or v > b + 0.35: continue
        if nome == 'fecho':
            out.append(grp(FUN[nome](t, v), 0, DYF))
        elif nome == 's1':
            out.append(grp(FUN[nome](t, v), whip(v, -5, b), DY1))
        else:
            dx = whip(v, a, b)
            if abs(dx) > 400: continue
            out.append(grp(FUN[nome](t, v), dx, DY))
    out.append('</svg>')
    return ''.join(out)
