"""Motion roteiro 1: 'Por que o joelho reclama no começo?'. Verde e lavanda (cores do app), chapados.
Cada quadro é função pura do tempo t. Tempos em v = tempo do arquivo da narração (um áudio só, já com CTA)."""
import sys, math
sys.path.insert(0, '/home/user/r1/tools')
from lib import *
import base as Bs
import pecas as P
from base import (painel, whip, Passada, corredor, chao_corre, _membro, _tenis, AZ, AMA, SHORT)

Bs.etiqueta = lambda *a, **kw: ''
P.etiqueta = lambda *a, **kw: ''
_cara_orig = P.cara_extra


def _cara(cara):
    if cara == 'duvida':
        return (f'<circle cx="-15" cy="-238" r="5" fill="{AZ}"/><circle cx="15" cy="-238" r="5" fill="{AZ}"/>'
                f'<path d="M -24 -253 L -8 -251" stroke="{AZ}" stroke-width="4" stroke-linecap="round"/>'
                f'<path d="M 8 -256 Q 16 -265 24 -257" stroke="{AZ}" stroke-width="4" fill="none" stroke-linecap="round"/>'
                f'<path d="M -11 -217 Q -5 -222 1 -217 Q 7 -212 12 -217" stroke="{AZ}" stroke-width="4.2" fill="none" stroke-linecap="round"/>')
    return _cara_orig(cara)


P.cara_extra = _cara

OFF = 0.25
# marcas da narração (segundos no arquivo da voz, transcrição palavra a palavra)
M = dict(atleta=4.64, relogio=5.96, segunda=7.52, joelho=8.72, isso=10.08, folego=11.8, rapido=12.68, semanas=13.33,
         tendao=14.8, devagar=16.8, meses=17.76, moto=18.8, ape=21.04, cafe=23.48, armadilha=25.38, mais=26.48,
         joelho2=28.4, pronto=29.12, promessa=31.92, conta=32.96, porisso=34.64, alterne=35.52, aumente=37.24,
         incomodar=39.04, pressa=40.8, medalha=41.92, plano=43.48, sobe=44.08, ritmo_t=44.88, voce=47.44,
         comecando=48.16, voltando=49.36, zero=50.64, certo=52.08, comeca=53.24, csd=54.32)
FIM = 55.44
CENAS = [('s1', -1.0, 11.62, 'L'), ('s2', 11.62, 24.62, 'A'), ('s3', 24.62, 34.6, 'L'),
         ('s4', 34.6, 42.84, 'A'), ('s5', 42.84, 47.3, 'L'), ('fecho', 47.3, 999, 'A')]
FECHO = CENAS[-1][1]
DUR = OFF + FIM + 2.6
WIPE_C = (180, 352)
DY = -21.0
DY1 = -12.0
DYF = 16.0
# paleta: verde e lavanda (cores do app)
VERDE_F, LAVANDA = '#22B35E', '#BFD3FF'
VERDE_E = '#0B3B29'          # texto sobre o verde
TINTA = NOITE                # texto sobre a lavanda
BTN, BTN_TXT = AMARELO_C, NOITE
AZUL2 = '#2F6BEA'


def bg(kind):
    return f'<rect x="-10" y="-10" width="{W + 20}" height="{H + 20}" fill="{VERDE_F if kind == "A" else LAVANDA}"/>'


def k(t):
    return t - OFF


# ------------------------------------------------------------------ peças
def pilula(cx, cy, label, size, p, fill=BRANCO, color=AZUL, icon=None):
    if p <= 0: return ''
    lw = tw(label, size, 800, -0.02)
    padx = size * 0.95
    iw = 22 if icon else 0
    ww = lw + 2 * padx + iw
    hh = size * 2.2
    x, y = -ww / 2, -hh / 2
    s = rrect(x, y, ww, hh, hh / 2, fill, NOITE, 3, (4, 5))
    if icon: s += f'<g transform="translate({x + padx + 8:.2f} 0)">{icon}</g>'
    s += text(x + padx + iw, size * 0.36, label, size, 800, color, 'start', -0.02)
    return grp(s, cx, cy, B(p))


def cartao(titulo, x=46, y=208, w=268, h=306, size=22):
    return rrect(x, y, w, h, 22, BRANCO, NOITE, 3, (6, 7)) + text(180, y + 38, titulo, size, 800, AZUL, 'middle', -0.04)


def linhas(y0, lst, v, t0, size=15, lh=20, op=1.0, step=0.12, color=AZUL, w=600):
    out = ''
    for i, ln in enumerate(lst):
        p = seg(v, t0 + i * step, 0.35)
        if p <= 0: continue
        out += text(180, y0 + i * lh + 8 * (1 - E(p)), ln, size, w, color, 'middle', -0.02, op=cl(p * 1.6) * op)
    return out


def troca(v, t_out, d=0.25):
    return 1 - seg(v, t_out - d, d)


def poeira(x, y, p):
    if p <= 0 or p >= 1: return ''
    s = ''
    for dx, dy, r in ((-26, -4, 9), (-42, -10, 7), (-56, -2, 6)):
        s += f'<circle cx="{x + dx * (0.6 + 0.6 * E(p)):.2f}" cy="{y + dy:.2f}" r="{r * (0.5 + E(p)):.2f}" fill="{BRANCO}" stroke="{NOITE}" stroke-width="2" opacity="{1 - p:.3f}"/>'
    return s


def anel_sinal(x, y, v, t0, cor='#D99A12'):
    if v < t0: return ''
    s = ''
    for n in range(3):
        if v - t0 < n * 0.42: continue
        p = (((v - t0) - n * 0.42) % 1.26) / 1.26
        s += f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{5 + 13 * E(p):.2f}" fill="none" stroke="{cor}" stroke-width="{3.2 * (1 - p) + 0.4:.2f}" opacity="{(1 - p) * 0.95:.3f}"/>'
    pk = seg(v, t0, 0.35)
    s += grp(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="6.5" fill="{AMARELO_C}" stroke="{NOITE}" stroke-width="2.4"/>', 0, 0, B(pk), ox=x, oy=y)
    for ang in (-35, 0, 35):
        a = math.radians(ang)
        r0, r1 = 13, 13 + 8 * E(seg(v, t0 + 0.05, 0.3))
        s += (f'<path d="M {x + r0 * math.cos(a):.2f} {y + r0 * math.sin(a):.2f} L {x + r1 * math.cos(a):.2f} {y + r1 * math.sin(a):.2f}" '
              f'stroke="{cor}" stroke-width="3.4" stroke-linecap="round" opacity="{cl(pk * 2):.3f}"/>')
    return s


def balao(cx, cy, label, p, size=15, tail=(-1, 1)):
    """balãozinho de fala com rabicho."""
    if p <= 0: return ''
    lw = tw(label, size, 800, -0.02)
    w, h = lw + 22, size * 2.0
    s = f'<path d="M {-6 * tail[0]:.1f} {h / 2 - 2:.1f} L {-16 * tail[0]:.1f} {h / 2 + 12:.1f} L {6 * tail[0]:.1f} {h / 2 - 2:.1f} Z" fill="{BRANCO}" stroke="{NOITE}" stroke-width="2.6" stroke-linejoin="round"/>'
    s += f'<rect x="{-w / 2 + 3:.1f}" y="{-h / 2 + 4:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{h / 2:.1f}" fill="{NOITE}"/>'
    s += f'<rect x="{-w / 2:.1f}" y="{-h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{h / 2:.1f}" fill="{BRANCO}" stroke="{NOITE}" stroke-width="2.6"/>'
    s += f'<path d="M {-6 * tail[0] + 2:.1f} {h / 2 - 1.3:.1f} L {6 * tail[0] - 2:.1f} {h / 2 - 1.3:.1f}" stroke="{BRANCO}" stroke-width="3"/>'
    s += text(0, size * 0.36, label, size, 800, AZUL, 'middle', -0.02)
    return grp(s, cx, cy, B(p), ox=0, oy=0)


def relogio_pulso(cx, cy, sc=1.0, brilho=0.0):
    """relógio de corrida (smartwatch) com pulseira."""
    s = (f'<rect x="-9" y="-26" width="18" height="52" rx="7" fill="{AZUL2}" stroke="{NOITE}" stroke-width="2.6"/>'
         f'<rect x="-14" y="-13" width="31" height="30" rx="9" fill="{NOITE}"/>'
         f'<rect x="-16" y="-16" width="32" height="32" rx="9" fill="{AZUL}" stroke="{NOITE}" stroke-width="2.6"/>'
         f'<rect x="-11" y="-11" width="22" height="22" rx="5" fill="#BFD3FF"/>'
         + text(0, 3.5, '5K', 9.5, 800, NOITE, 'middle', -0.02))
    if brilho > 0:
        for ang in (-60, -20, 20):
            a = math.radians(ang - 90)
            r0, r1 = 24, 24 + 9 * E(brilho)
            s += (f'<path d="M {r0 * math.cos(a):.2f} {r0 * math.sin(a):.2f} L {r1 * math.cos(a):.2f} {r1 * math.sin(a):.2f}" '
                  f'stroke="{AMARELO_C}" stroke-width="3.4" stroke-linecap="round" opacity="{1 - seg(brilho, 0.7, 0.3):.3f}"/>')
    return f'<g transform="translate({cx:.2f} {cy:.2f}) scale({sc:.4f})">{s}</g>'


def moto(cx, cy, sc=1.0, v=0.0):
    """motinho simpática (scooter) com linhas de velocidade."""
    s = ''
    for i, (dy, ln) in enumerate(((-14, 22), (-4, 30), (6, 18))):
        s += f'<path d="M {-42 - ln:.1f} {dy} L -40 {dy}" stroke="{BRANCO}" stroke-width="3" stroke-linecap="round" opacity=".9"/>'
    s += f'<circle cx="-20" cy="12" r="10" fill="{NOITE}"/><circle cx="-20" cy="12" r="4" fill="{BRANCO}"/>'
    s += f'<circle cx="22" cy="12" r="10" fill="{NOITE}"/><circle cx="22" cy="12" r="4" fill="{BRANCO}"/>'
    s += (f'<path d="M -32 4 Q -30 -12 -10 -12 L 6 -12 L 12 4 L 30 4 L 18 -24 L 26 -24" fill="none" stroke="{NOITE}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>'
          f'<path d="M -32 6 Q -30 -12 -10 -12 L 6 -12 L 12 4 L 26 4 Q 30 10 22 10 L -28 10 Z" fill="{VERMELHO}" stroke="{NOITE}" stroke-width="3" stroke-linejoin="round"/>'
          f'<rect x="-24" y="-20" width="22" height="8" rx="4" fill="{NOITE}"/>'
          f'<path d="M 20 -24 L 32 -24" stroke="{NOITE}" stroke-width="4" stroke-linecap="round"/>'
          f'<circle cx="28" cy="-6" r="3.5" fill="{AMARELO_C}" stroke="{NOITE}" stroke-width="1.8"/>')
    bob = 1.2 * math.sin(v * 30)
    return f'<g transform="translate({cx:.2f} {cy + bob:.2f}) scale({sc:.4f})">{s}</g>'


def pegada(x, y, rot, op, esq=True):
    s = (f'<ellipse cx="0" cy="0" rx="5" ry="8" fill="{AZUL}"/>'
         f'<ellipse cx="0" cy="11" rx="3.6" ry="4" fill="{AZUL}"/>')
    return f'<g transform="translate({x:.2f} {y:.2f}) rotate({rot})" opacity="{op:.3f}">{s}</g>'


def cafe(cx, cy, sc, v, vapor=1.0):
    s = (f'<path d="M -12 -10 L 12 -10 L 9 12 Q 0 16 -9 12 Z" fill="{BRANCO}" stroke="{NOITE}" stroke-width="2.6" stroke-linejoin="round"/>'
         f'<path d="M 11 -5 Q 21 -4 18 4 Q 15 9 10 7" fill="none" stroke="{NOITE}" stroke-width="2.6" stroke-linecap="round"/>'
         f'<path d="M -10 -6 L 10 -6" stroke="#8A4B24" stroke-width="3.4" stroke-linecap="round"/>'
         f'<ellipse cx="0" cy="16" rx="17" ry="3.6" fill="{BRANCO}" stroke="{NOITE}" stroke-width="2.4"/>')
    for i, dx in enumerate((-5, 4)):
        q = (v * 0.8 + i * 0.45) % 1
        s += (f'<path d="M {dx} {-14 - 12 * q:.2f} q 4 -5 0 -10 q -4 -5 0 -10" stroke="{AZUL}" stroke-width="2.4" fill="none" stroke-linecap="round" '
              f'opacity="{vapor * (1 - q) * 0.8:.3f}"/>')
    return f'<g transform="translate({cx:.2f} {cy:.2f}) scale({sc:.4f})">{s}</g>'


def conta(cx, cy, p, v):
    """notinha da conta caindo."""
    if p <= 0: return ''
    w, h = 50, 62
    zig = ' '.join(f'L {-w / 2 + (i + 1) * w / 8:.1f} {h / 2 - (4 if i % 2 == 0 else 0)}' for i in range(8))
    s = (f'<path d="M {-w / 2 + 3} {-h / 2 + 4} L {w / 2 + 3} {-h / 2 + 4} L {w / 2 + 3} {h / 2 + 4} L {-w / 2 + 3} {h / 2 + 4} Z" fill="{NOITE}"/>'
         f'<path d="M {-w / 2} {-h / 2} L {w / 2} {-h / 2} L {w / 2} {h / 2} {zig} L {-w / 2} {h / 2} Z" fill="{BRANCO}" stroke="{NOITE}" stroke-width="2.6" stroke-linejoin="round"/>'
         + text(0, -h / 2 + 15, 'CONTA', 9.5, 800, VERMELHO, 'middle', 0.06)
         + ''.join(f'<path d="M -16 {-h / 2 + 24 + i * 8} L {16 - (i % 2) * 8} {-h / 2 + 24 + i * 8}" stroke="{AZUL}" stroke-width="2.2" stroke-linecap="round" opacity=".55"/>' for i in range(3))
         + f'<path d="M -16 {h / 2 - 10} L 16 {h / 2 - 10}" stroke="{AZUL}" stroke-width="3" stroke-linecap="round"/>')
    ang = -14 + 10 * (1 - E(p)) + 3 * math.sin(v * 2.4)
    return grp(s, cx, cy - 40 * (1 - E(p)), 0.6 + 0.4 * B(p), rot=ang, op=cl(p * 3))


def medalha(cx, cy, p, v, x_p=0.0):
    if p <= 0: return ''
    s = (f'<path d="M -12 -40 L -4 -12 M 12 -40 L 4 -12" stroke="{AZUL2}" stroke-width="8" stroke-linecap="round"/>'
         f'<circle cx="2" cy="6" r="17" fill="{NOITE}"/>'
         f'<circle cx="0" cy="4" r="17" fill="#F6C431" stroke="{NOITE}" stroke-width="2.6"/>'
         f'<circle cx="0" cy="4" r="10.5" fill="none" stroke="#D99A12" stroke-width="2.4"/>'
         + text(0, 8.5, '1', 12, 800, '#8A4B24', 'middle', 0))
    if x_p > 0:
        s += grp(badge(16, -10, False, 11, 2.4), 0, 0, B(x_p), ox=16, oy=-10)
    ang = 10 * math.sin(v * 3.2)
    return grp(f'<g transform="rotate({ang:.2f} 0 -40)">{s}</g>', cx, cy, B(p))


# ------------------------------------------------------------------ cena 1
def _p1(v):
    f = seg(v, M['joelho'] - 0.2, 0.35)
    return dict(k=1 - 0.85 * f, T=0.62, Lland=36, Lpush=50, lift=44, heel=8, vel=lerp(380, 120, f))


P1 = Passada(-1.5, 12.0, _p1)
SC1, X1, GY1 = 0.62, 150, 510
PARA1 = M['joelho'] + 0.05


def cena1(t, v):
    s = title(180, 90, [[('Por', TINTA), ('que', TINTA), ('o', TINTA)], [('joelho', LARANJA), ('reclama', LARANJA)],
                        [('no', TINTA), ('começo?', TINTA)]], 28, v, -0.25, 0.09)
    pin = seg(v, -0.3, 0.45)
    g = chao_corre(40, 320, GY1, P1.dist(min(v, PARA1)) * SC1, col=TINTA)
    if v < PARA1:
        g += corredor(P1, v, X1, GY1, SC1, gordo=True, cara='feliz')
    else:
        pp = seg(v, PARA1, 0.3)
        curva = 0.35 * E(seg(v, PARA1, 0.35))
        body = P.parado(v, cara='duvida', gordo=True, curva=curva, mao=0.0, outra='joelho', musica=False)
        g += grp(f'<g transform="translate({X1} {GY1}) scale({SC1})">{body}</g>', 0, 0, 0.94 + 0.06 * B(pp), ox=X1, oy=GY1)
        g += poeira(X1 - 6, GY1 - 4, seg(v, PARA1 - 0.05, 0.5))
        kx, ky = X1 + (16 + 6 * curva) * SC1, GY1 - 58 * SC1
        g += anel_sinal(kx, ky, v, M['joelho'] + 0.25)
        g += balao(kx + 52, ky - 44, 'Ei!', seg(v, M['joelho'] + 0.4, 0.35), 16)
    s += grp(g, 0, 0, B(pin), ox=X1, oy=GY1)
    # relógio novo no canto
    pr = seg(v, M['relogio'] - 0.15, 0.4)
    pr_out = seg(v, M['joelho'] - 0.3, 0.3)
    if pr > 0 and pr_out < 1:
        s += grp(relogio_pulso(258, 330, 1.15, seg(v, M['relogio'] + 0.1, 0.6)), 0, 0, B(pr) * (1 - E(pr_out)), ox=258, oy=330)
    # semana 1 / semana 2
    o1 = troca(v, M['segunda'] - 0.05)
    if o1 > 0:
        s += grp(pilula(180, 222, 'Semana 1: atleta', 15, seg(v, M['atleta'] - 0.2, 0.4)), op=o1)
    s += pilula(180, 222, 'Semana 2', 15, seg(v, M['segunda'] - 0.05, 0.4), fill=AMARELO_C)
    s += pilula(180, 566, 'Isso tem explicação.', 15, seg(v, M['isso'] - 0.1, 0.45))
    return s


# ------------------------------------------------------------------ cena 2: fôlego x tendão
BX0, BX1 = 70, 290


def barra(y, frac, cor):
    s = f'<rect x="{BX0}" y="{y}" width="{BX1 - BX0}" height="16" rx="8" fill="#E8EEFF" stroke="{AZUL}" stroke-width="2.2"/>'
    if frac > 0.005:
        s += f'<rect x="{BX0}" y="{y}" width="{max(16, (BX1 - BX0) * frac):.2f}" height="16" rx="8" fill="{cor}" stroke="{AZUL}" stroke-width="2.2"/>'
    return s


def cena2(t, v):
    s = cartao('Fôlego x tendão')
    # fôlego: enche rápido
    pl1 = seg(v, M['folego'] - 0.2, 0.35)
    s += grp(text(BX0, 284, 'Fôlego', 17, 800, AZUL, 'start', -0.03), 0, 0, op=cl(pl1 * 2))
    f1 = E(seg(v, M['rapido'] - 0.3, 1.0))
    s += grp(barra(296, f1, VERDE_F), op=cl(pl1 * 2))
    s += grp(text(BX1, 332, 'em semanas', 13, 700, VERDE_E, 'end', -0.02), 0, 6 * (1 - E(seg(v, M['semanas'] - 0.1, 0.35))),
             op=cl(seg(v, M['semanas'] - 0.1, 0.35) * 2))
    # moto chega no fim da barra
    pm = seg(v, M['moto'] - 0.25, 0.7)
    if pm > 0:
        mx = lerp(-60, 252, E(pm))
        s += moto(mx, 270, 0.62, v)
    # tendão: enche devagar
    pl2 = seg(v, M['tendao'] - 0.2, 0.35)
    s += grp(text(BX0, 384, 'Tendão e articulação', 17, 800, AZUL, 'start', -0.03), 0, 0, op=cl(pl2 * 2))
    f2 = 0.28 * IO(seg(v, M['tendao'] + 0.3, 3.2))
    s += grp(barra(396, f2, AZUL2), op=cl(pl2 * 2))
    s += grp(text(BX1, 432, 'em meses', 13, 700, AZUL2, 'end', -0.02), 0, 6 * (1 - E(seg(v, M['meses'] - 0.1, 0.35))),
             op=cl(seg(v, M['meses'] - 0.1, 0.35) * 2))
    # pegadas e cafezinho
    for i in range(4):
        pp = seg(v, M['ape'] - 0.1 + i * 0.28, 0.2)
        if pp <= 0: continue
        s += pegada(80 + i * 15, 436 - (4 if i % 2 else -4), 90, cl(pp * 2))
    pc = seg(v, M['cafe'] - 0.15, 0.4)
    if pc > 0:
        s += grp(cafe(156, 434, 0.8, v), 0, 0, B(pc), ox=156, oy=446)
    # frases
    s += linhas(478, ['O fôlego vem de moto.'], v, M['moto'] - 0.05, size=15, w=700)
    s += linhas(500, ['O tendão vem a pé.'], v, M['ape'] - 0.05, size=15, w=700)
    s += pilula(180, 566, 'E ainda para pro cafezinho.', 14, seg(v, M['cafe'] - 0.25, 0.45))
    return s


# ------------------------------------------------------------------ cena 3: a armadilha
def _p3(v):
    f = seg(v, M['mais'] - 0.2, 0.8)
    return dict(k=1, T=lerp(0.62, 0.5, f), Lland=36, Lpush=lerp(50, 60, f), lift=lerp(44, 52, f), heel=8, vel=lerp(360, 520, f))


P3 = Passada(23.5, 35.5, _p3)
PX_, PY_, PW_, PH_ = 62, 258, 236, 150


def cena3(t, v):
    s = cartao('A armadilha')
    gy = 398
    g = chao_corre(64, 296, gy, P3.dist(v) * 0.36, col=AZUL)
    g += corredor(P3, v, 118, gy, 0.36, gordo=True, cara='feliz')
    # vento de empolgação atrás do cheinho
    pw = seg(v, M['mais'] - 0.1, 0.4)
    for i, (dy, ln) in enumerate(((-70, 24), (-52, 34), (-34, 20))):
        q = (v * 2.2 + i * 0.3) % 1
        if pw > 0:
            g += f'<path d="M {82 - 20 * q:.1f} {gy + dy} L {82 - 20 * q - ln:.1f} {gy + dy}" stroke="{AZUL}" stroke-width="2.6" stroke-linecap="round" opacity="{0.6 * pw * (1 - q):.3f}"/>'
    g += balao(150, 296, 'Bora mais!', seg(v, M['mais'] - 0.05, 0.35), 12, tail=(1, 1)) if v < M['joelho2'] + 0.1 else ''
    # o Joelho aparece à direita
    pj = seg(v, M['joelho2'] - 0.1, 0.45)
    if pj > 0:
        key = 'joelhoDor' if v >= M['conta'] - 0.05 else 'joelho'
        g += grp(art(key, 208, 296, 76, 104, t), 0, 0, B(pj), ox=246, oy=400)
        g += balao(230, 290, 'Calma aí!', seg(v, M['pronto'] - 0.05, 0.35), 12, tail=(1, 1)) if v < M['conta'] - 0.1 else ''
        g += conta(262, 340, seg(v, M['conta'] - 0.05, 0.45), v)
    s += painel(PX_, PY_, PW_, PH_, g, '#E8EEFF', cid='pa3')
    s += grp(badge(292, 262, False, 14), 0, 0, B(seg(v, M['pronto'] + 0.25, 0.35)), ox=292, oy=262)
    o1 = troca(v, M['promessa'] - 0.1)
    s += linhas(446, ['O fôlego deixa correr mais,', 'mas o joelho ainda', 'não está pronto.'], v, M['mais'] - 0.1, op=o1, step=0.8)
    s += linhas(456, ['É o fôlego fazendo a promessa...'], v, M['promessa'] - 0.05, size=15, w=700)
    s += linhas(480, ['e o joelho pagando a conta.'], v, M['conta'] - 0.05, size=15, w=700)
    s += pilula(180, 566, 'Fôlego promete, joelho paga.', 14, seg(v, M['conta'] + 0.5, 0.45), fill=AMARELO_C)
    return s


# ------------------------------------------------------------------ cena 4: por isso
def cena4(t, v):
    s = cartao('Por isso:')
    rows = [('Corre e caminha', M['alterne'] - 0.1), ('Sobe aos poucos', M['aumente'] - 0.1), ('Incomodou? Diminui', M['incomodar'] - 0.1)]
    for i, (lab, t0) in enumerate(rows):
        p = seg(v, t0, 0.35)
        if p <= 0: continue
        y = 290 + i * 62
        row = (f'<circle cx="{86 + 2}" cy="{y + 3}" r="16" fill="{NOITE}"/>'
               f'<circle cx="86" cy="{y}" r="16" fill="{AMARELO_C}" stroke="{NOITE}" stroke-width="2.6"/>'
               + text(86, y + 6, str(i + 1), 16, 800, NOITE, 'middle', 0)
               + text(114, y + 6.5, lab, 18, 800, AZUL, 'start', -0.03))
        s += grp(row, 14 * (1 - E(p)), 0, op=cl(p * 2))
        s += grp(badge(286, y - 22, True, 9, 2.2), 0, 0, B(seg(v, t0 + 0.5, 0.3)), ox=286, oy=y - 22) if i < 3 and False else ''
    s += medalha(180, 486, seg(v, M['pressa'] - 0.1, 0.45), v, seg(v, M['medalha'] - 0.05, 0.35))
    s += pilula(180, 566, 'Pressa não ganha medalha.', 15, seg(v, M['pressa'] - 0.05, 0.45), fill=AMARELO_C)
    return s


# ------------------------------------------------------------------ cena 5: o plano do app (tela real)
SCR_W, SCR_H = 160, 298
SRC_Y0 = 68
SC_IMG = SCR_W / 432
T_APP = M['plano'] - 0.6


def tela_app(v, sx, sy):
    i = int(cl((v - T_APP) * 30, 0, 119))
    return (f'<image href="/home/user/r1/app/corre/{i + 1:04d}.png" x="{sx:.2f}" y="{sy - SRC_Y0 * SC_IMG:.2f}" '
            f'width="{SCR_W}" height="{936 * SC_IMG:.2f}" preserveAspectRatio="none"/>')


def celular(cx, cy, sc, v):
    if sc <= 0.001: return ''
    BZ = 4.5
    W_, H_ = SCR_W + 2 * BZ, SCR_H + 2 * BZ
    x0, y0 = -W_ / 2, -H_ / 2
    s = rrect(x0, y0, W_, H_, 26, '#10183A', NOITE, 2, (5, 6))
    sx, sy = x0 + BZ, y0 + BZ
    s += f'<clipPath id="cel"><rect x="{sx}" y="{sy}" width="{SCR_W}" height="{SCR_H}" rx="22"/></clipPath>'
    s += f'<g clip-path="url(#cel)">{tela_app(v, sx, sy)}</g>'
    return grp(s, cx, cy, sc)


def cena5(t, v):
    pc = seg(v, M['plano'] - 0.55, 0.5)
    s = celular(180, 366, B(pc), v)
    s += pilula(180, 566, 'No ritmo do tendão, não do fôlego.', 13, seg(v, M['ritmo_t'] - 0.15, 0.45))
    return s


# ------------------------------------------------------------------ fecho
def opcao_fecho(cy, label, p, w=196):
    if p <= 0: return ''
    h = 40
    s = rrect(-w / 2, -h / 2, w, h, 14, BRANCO, NOITE, 3, (4, 5))
    s += f'<circle cx="{-w / 2 + 22}" cy="0" r="8" fill="{BRANCO}" stroke="{AZUL}" stroke-width="2.6"/>'
    s += text(-w / 2 + 40, 5.6, label, 16, 800, AZUL, 'start', -0.02)
    return grp(s, 180, cy, B(p))


def botao():
    fs = 14
    lw = tw('Começar hoje', fs, 800, -0.02)
    aw = 12
    bw_ = lw + 8 + aw + 36
    bt = rrect(-bw_ / 2, -17, bw_, 34, 17, BTN, NOITE, 2.5, (3, 4))
    x0 = -bw_ / 2 + 18
    bt += text(x0, 5.0, 'Começar hoje', fs, 800, BTN_TXT, 'start', -0.02)
    ax_ = x0 + lw + 8
    bt += (f'<path d="M {ax_:.2f} 0 L {ax_ + aw:.2f} 0 M {ax_ + aw - 4.5:.2f} -4.5 L {ax_ + aw:.2f} 0 L {ax_ + aw - 4.5:.2f} 4.5" '
           f'fill="none" stroke="{BTN_TXT}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>')
    return bt


def fecho(t, v):
    s = logo(180, 84, 38, AMARELO_C, VERDE_E, t=v, t0=FECHO + 0.05)
    pe = seg(v, M['voce'] - 0.1, 0.35)
    s += grp(text(180, 248, 'E você?', 19, 800, BRANCO, 'middle', -0.03), 0, 8 * (1 - E(pe)), op=cl(pe * 1.8))
    s += opcao_fecho(290, 'Tô começando', seg(v, M['comecando'] - 0.1, 0.4))
    s += opcao_fecho(340, 'Tô voltando', seg(v, M['voltando'] - 0.1, 0.4))
    s += title(180, 384, [[('Do', VERDE_E), ('zero', VERDE_E), ('aos', VERDE_E), ('5K,', BRANCO)],
                          [('no', VERDE_E), ('ritmo', VERDE_E), ('certo.', BRANCO)]], 25, v, M['zero'] - 0.05, 0.16)
    tb = M['comeca'] - 0.1
    pb = seg(v, tb, 0.5)
    pulse = 1 + 0.035 * max(0, math.sin((v - tb - 0.6) * 4.2)) if v > tb + 0.6 else 1
    if pb > 0:
        s += grp(botao(), 180, 506, B(pb) * pulse)
    return s


FUN = {'s1': cena1, 's2': cena2, 's3': cena3, 's4': cena4, 's5': cena5, 'fecho': fecho}


def mini(op=1.0, dy=0.0, kind='A'):
    if op <= 0: return ''
    cb, ca = (AMARELO_C, VERDE_E) if kind == 'A' else (LARANJA, NOITE)
    return f'<g opacity="{op:.3f}">{logo(180, 96 + dy, 23, cb, ca, sw=2)}</g>'


def mini_state(v):
    pin = seg(v, CENAS[1][1] + 0.05, 0.4)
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
