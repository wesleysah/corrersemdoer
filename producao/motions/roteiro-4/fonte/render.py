"""Motion roteiro 4: 'O semáforo do corredor'. Laranja e azul. Texto e narração exatamente como no PDF.
Cada quadro é função pura do tempo t. Tempos em v = tempo do arquivo da narração (um áudio só, já com CTA)."""
import sys, math, json
sys.path.insert(0, '/home/user/r4/tools')
from lib import *
import base as Bs
import pecas as P
from base import (painel, whip, Passada, corredor, chao_corre, _membro, _tenis, AZ, AMA, SHORT)

# sem etiqueta de preço neste roteiro (assunto sério, não é sobre tênis)
Bs.etiqueta = lambda *a, **kw: ''
P.etiqueta = lambda *a, **kw: ''

_cara_orig = P.cara_extra


def _cara(cara):
    if cara == 'duvida':
        return (f'<circle cx="-15" cy="-238" r="5" fill="{AZ}"/><circle cx="15" cy="-238" r="5" fill="{AZ}"/>'
                f'<path d="M -24 -253 L -8 -251" stroke="{AZ}" stroke-width="4" stroke-linecap="round"/>'
                f'<path d="M 8 -256 Q 16 -265 24 -257" stroke="{AZ}" stroke-width="4" fill="none" stroke-linecap="round"/>'
                f'<path d="M -11 -217 Q -5 -222 1 -217 Q 7 -212 12 -217" stroke="{AZ}" stroke-width="4.2" fill="none" stroke-linecap="round"/>')
    if cara == 'calmo':
        return (f'<path d="M -22 -238 Q -15 -233 -8 -238" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
                f'<path d="M 8 -238 Q 15 -233 22 -238" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
                f'<path d="M -10 -220 Q 0 -213 10 -220" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round"/>')
    return _cara_orig(cara)


P.cara_extra = _cara

OFF = 0.25
WORDS = json.load(open('/home/user/r4/aud/words.json'))
VOZ_DUR = 38.88


def w_(txt, n=1):
    """início da n-ésima ocorrência da palavra (sem pontuação) na narração."""
    k = 0
    for t_, a, b in WORDS:
        if t_.strip('.,:?').lower() == txt.lower():
            k += 1
            if k == n: return a
    raise KeyError(txt)


M = dict(joelho=w_('joelho'), sinal=w_('sinal'), para=w_('Para'), tudo=w_('tudo'), continua=w_('continua'),
         decidir=w_('decidir'), regra=w_('regra'), simples=w_('simples'),
         verde=w_('Verde'), nenhum=w_('nenhum'), ou_so=w_('ou', 2), segue=w_('Segue'),
         amarelo=w_('Amarelo'), incomodou=w_('incomodou'), pe=w_('Pé'), o_prox=w_('próximo') - 0.12, observa=w_('observa'),
         vermelho=w_('Vermelho'), dor=w_('dor'), para2=w_('Para', 2), se=w_('se'), profissional=w_('profissional'),
         app=w_('app'), depois=w_('depois'), pergunto=w_('pergunto'), corpo=w_('corpo'), treino_seg=w_('seguinte', 2) - 0.24,
         ajusta=w_('ajusta'), salva=w_('Salva'), corre=w_('Corre'), ritmo=w_('ritmo'), corpo2=w_('corpo', 2))
FIM = WORDS[-1][2]

CENAS = [('s1', -1.0, M['verde'] - 0.2, 'A'), ('s2', M['verde'] - 0.2, M['amarelo'] - 0.2, 'L'),
         ('s3', M['amarelo'] - 0.2, M['vermelho'] - 0.2, 'A'), ('s4', M['vermelho'] - 0.2, M['app'] - 0.2, 'L'),
         ('s5', M['app'] - 0.2, M['salva'] - 0.2, 'A'), ('s6', M['salva'] - 0.2, M['corre'] - 0.2, 'L'),
         ('fecho', M['corre'] - 0.2, 999, 'A')]
FECHO = CENAS[-1][1]
DUR = OFF + FIM + 3.0
WIPE_C = (180, 352)
DY = -21.0   # cenas 2 a 6 e logo pequeno: mesmo respiro em cima e embaixo
DY1 = 4.0    # cena 1
DYF = 16.0    # fecho
# paleta deste motion: rosa e areia (cores do app), chapadas
AREIA, ROSA, TINTA, DEST = '#F2E8D5', '#FF8FA3', '#14296F', LARANJA
AMBAR = '#D99A12'
BTN, BTN_TXT = LARANJA, BRANCO


def bg(kind):
    return f'<rect x="-10" y="-10" width="{W + 20}" height="{H + 20}" fill="{AREIA if kind == "A" else ROSA}"/>'

LUZ = {'r': VERMELHO, 'y': '#F6DD2B', 'g': '#22B35E'}
APAGADA = '#3F4F96'
BOX_VD = '#E2F5E8'


def k(t):
    return t - OFF


# ------------------------------------------------------------------ peças
def semaforo(cx, top, h, lit=None, p=1.0, v=0.0, sombra=True):
    """semáforo no estilo do app: caixa azul, vermelho em cima, verde embaixo. lit em 'r','y','g'."""
    w = h * 0.395
    x = cx - w / 2
    s = ''
    if sombra:
        s += f'<rect x="{x + 4:.2f}" y="{top + 5:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{w * 0.42:.2f}" fill="{NOITE}"/>'
    s += f'<rect x="{x:.2f}" y="{top:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{w * 0.42:.2f}" fill="{AZUL}" stroke="{NOITE}" stroke-width="2.5"/>'
    r = w * 0.245
    for key, fy in (('r', 0.21), ('y', 0.5), ('g', 0.79)):
        cy = top + h * fy
        s += f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="{APAGADA}"/>'
        if lit == key and p > 0:
            pulse = 1 + 0.06 * math.sin(v * 5.0)
            s += f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r * 1.42 * pulse * B(p):.2f}" fill="none" stroke="{LUZ[key]}" stroke-width="{r * 0.2:.2f}" opacity="{0.9 * cl(p * 2):.3f}"/>'
            s += grp(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="{LUZ[key]}" stroke="{BRANCO}" stroke-width="{r * 0.22:.2f}"/>',
                     0, 0, 0.6 + 0.4 * B(p), ox=cx, oy=cy, op=cl(p * 2.5))
    return s


def luz_y(top, h, key):
    return top + h * {'r': 0.21, 'y': 0.5, 'g': 0.79}[key]


def seta_luz(x, y, p, v):
    """setinha apontando para a luz acesa (como no storyboard)."""
    if p <= 0: return ''
    dx = 3 * math.sin(v * 6)
    s = (f'<path d="M {x + 26:.2f} {y:.2f} L {x:.2f} {y:.2f} M {x + 8:.2f} {y - 7:.2f} L {x:.2f} {y:.2f} L {x + 8:.2f} {y + 7:.2f}" '
         f'fill="none" stroke="{AZUL}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>')
    return grp(s, dx + 10 * (1 - E(p)), 0, op=cl(p * 2))


def pill_dot(cx, cy, label, size, dot, p, fill=BRANCO, color=AZUL):
    """pílula com a bolinha da cor do sinal à esquerda."""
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


def cartao(titulo, dot, p_dot, v, x=46, y=208, w=268, h=306, size=22):
    s = rrect(x, y, w, h, 22, BRANCO, NOITE, 3, (6, 7))
    lw = tw(titulo, size, 800, -0.04)
    r = 8
    tot = lw + 2 * r + 10
    x0 = 180 - tot / 2
    if dot:
        s += grp(f'<circle cx="{x0 + r:.2f}" cy="{y + 36 - size * 0.32:.2f}" r="{r}" fill="{dot}" stroke="{NOITE}" stroke-width="2.4"/>',
                 0, 0, B(p_dot), ox=x0 + r, oy=y + 36 - size * 0.32)
        s += text(x0 + 2 * r + 10, y + 36, titulo, size, 800, AZUL, 'start', -0.04)
    else:
        s += text(180, y + 36, titulo, size, 800, AZUL, 'middle', -0.04)
    return s


def linhas(y0, lst, v, t0, size=15, lh=20, op=1.0, step=0.12):
    """linhas de apoio centralizadas, uma depois da outra a partir de t0."""
    out = ''
    for i, ln in enumerate(lst):
        p = seg(v, t0 + i * step, 0.35)
        if p <= 0: continue
        out += text(180, y0 + i * lh + 8 * (1 - E(p)), ln, size, 600, AZUL, 'middle', -0.02, op=cl(p * 1.6) * op)
    return out


def troca(v, t_out, d=0.25):
    """opacidade de um bloco que sai em t_out."""
    return 1 - seg(v, t_out - d, d)


def poeira(x, y, p):
    """nuvenzinha de freada."""
    if p <= 0 or p >= 1: return ''
    s = ''
    for i, (dx, dy, r) in enumerate(((-26, -4, 9), (-42, -10, 7), (-56, -2, 6))):
        rr = r * (0.5 + E(p))
        s += f'<circle cx="{x + dx * (0.6 + 0.6 * E(p)):.2f}" cy="{y + dy:.2f}" r="{rr:.2f}" fill="{BRANCO}" stroke="{NOITE}" stroke-width="2" opacity="{1 - p:.3f}"/>'
    return s


def anel_sinal(x, y, v, t0):
    """sinal no joelho: anéis amarelos saindo do ponto + traços de alerta."""
    if v < t0: return ''
    s = ''
    for n in range(3):
        a = ((v - t0) - n * 0.42) % 1.26
        if v - t0 < n * 0.42: continue
        p = a / 1.26
        s += f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{5 + 13 * E(p):.2f}" fill="none" stroke="{AMBAR}" stroke-width="{3.2 * (1 - p) + 0.4:.2f}" opacity="{(1 - p) * 0.95:.3f}"/>'
    pk = seg(v, t0, 0.35)
    s += grp(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="6.5" fill="{AMARELO_C}" stroke="{NOITE}" stroke-width="2.4"/>', 0, 0, B(pk), ox=x, oy=y)
    for ang in (-35, 0, 35):
        a = math.radians(ang)
        r0, r1 = 13, 13 + 8 * E(seg(v, t0 + 0.05, 0.3))
        s += (f'<path d="M {x + r0 * math.cos(a):.2f} {y + r0 * math.sin(a):.2f} L {x + r1 * math.cos(a):.2f} {y + r1 * math.sin(a):.2f}" '
              f'stroke="{AMBAR}" stroke-width="3.4" stroke-linecap="round" opacity="{cl(pk * 2):.3f}"/>')
    return s


def sentado(v, cara='calmo', camisa=AMA, respira=1.0):
    """sabichão sentado no banco, de perfil para a direita (chão em y=0)."""
    resp = math.sin(v * 2 * math.pi * 0.35) * respira
    hip = (-4, -76)
    s = f'<ellipse cx="10" cy="2" rx="62" ry="8" fill="{AZ}" opacity="0.14"/>'
    # banco
    s += (f'<rect x="-54" y="-70" width="112" height="12" rx="5" fill="#C98A4B" stroke="{AZ}" stroke-width="3.4"/>'
          f'<path d="M -42 -58 L -42 0 M 46 -58 L 46 0" stroke="{AZ}" stroke-width="5" stroke-linecap="round"/>')
    for i, dx in enumerate((-6, 4)):
        kn = (hip[0] + 58 + dx * 0.3, -82)
        an = (kn[0] + 4, -12)
        s += _membro([(hip[0] + dx, hip[1]), kn, an], '#E3A77C' if i == 0 else PELE)
        s += _tenis(an[0] + 6, an[1] - 1, 0)
    up = f'translate({hip[0]:.2f} {hip[1] + 110:.2f})'
    corpo = (f'<path d="M -36 -118 L 36 -118 L 38 -86 L 4 -86 L 0 -96 L -4 -86 L -38 -86 Z" fill="{SHORT}" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>')
    corpo += (f'<g transform="translate(0 -110) scale({1 + 0.02 * resp:.4f} 1) translate(0 110)">'
              f'<rect x="-40" y="-202" width="80" height="90" rx="30" fill="{camisa}" stroke="{AZ}" stroke-width="4"/>'
              f'<rect x="-18" y="-172" width="36" height="26" rx="5" fill="#FFFDF8" stroke="{AZ}" stroke-width="3"/>'
              f'<path d="M -10 -162 L 10 -162 M -10 -155 L 4 -155" stroke="{AZ}" stroke-width="2.6" stroke-linecap="round"/></g>')
    # braço: ombro, cotovelo, mão apoiada na coxa
    sh, el, hd = (16, -178), (34, -134), (56, -104)
    corpo += _membro([sh, el, hd], camisa, 26, 18) + f'<circle cx="{hd[0]}" cy="{hd[1]}" r="10.5" fill="{PELE}" stroke="{AZ}" stroke-width="4"/>'
    corpo += f'<g transform="translate(0 {-1.5 * resp:.2f})">{P.cabeca(cara, 0.0, False, v)}</g>'
    s += f'<g transform="{up}">{corpo}</g>'
    return s


def zz(cx, cy, v, op=1.0):
    s = ''
    for i in range(3):
        a = ((v * 0.7) + i / 3) % 1
        o = cl(a / 0.15) * cl((1 - a) / 0.3) * op
        if o <= 0: continue
        sz = 10 + 4 * i
        s += text(cx + 10 * a + i * 7, cy - 26 * a - i * 9, 'z', sz, 800, AZUL, 'middle', 0, op=o)
    return s


# ------------------------------------------------------------------ cena 1: o joelho deu um sinal
def _p1(v):
    f = seg(v, M['joelho'] - 0.15, 0.3)
    return dict(k=1 - 0.85 * f, T=0.62, Lland=36, Lpush=50, lift=44, heel=8, vel=lerp(380, 120, f))


P1 = Passada(-1.5, 4.0, _p1)
SC1, X1, GY1 = 0.66, 136, 524
PARA1 = M['joelho'] + 0.12


def cena1(t, v):
    s = ''
    s += title(180, 100, [[('O', TINTA), ('semáforo', DEST)], [('do', TINTA), ('corredor', TINTA)]], 32, v, -0.25, 0.09)
    # chão e cheinho
    pin = seg(v, -0.3, 0.45)
    g = chao_corre(40, 320, GY1, P1.dist(min(v, PARA1)) * SC1, col=TINTA)
    if v < PARA1:
        g += corredor(P1, v, X1, GY1, SC1, gordo=True, cara='feliz')
    else:
        pp = seg(v, PARA1, 0.3)
        curva = 0.35 * E(seg(v, PARA1, 0.35))
        body = P.parado(v, cara='duvida', gordo=True, curva=curva, mao=0.0, outra='joelho', musica=False)
        g += f'<g transform="translate({X1} {GY1}) scale({SC1})">{body}</g>'
        g = grp(g, 0, 0, 0.94 + 0.06 * B(pp), ox=X1, oy=GY1)
        g += poeira(X1 - 6, GY1 - 4, seg(v, PARA1 - 0.05, 0.5))
        # sinal no joelho
        kx, ky = X1 + (16 + 6 * curva) * SC1, GY1 - 58 * SC1
        g += anel_sinal(kx, ky, v, M['sinal'] - 0.05)
    s += grp(g, 0, 0, B(pin), ox=X1, oy=GY1)
    # 'Para tudo' / 'ou continua?'
    pout = seg(v, M['decidir'] - 0.3, 0.3)
    if pout < 1:
        s += grp(pill_dot(112, 262, 'Para tudo', 15, VERMELHO, seg(v, M['tudo'] - 0.25, 0.4)), 0, -10 * E(pout), op=1 - pout)
        s += grp(pill_dot(226, 304, 'ou continua?', 15, '#22B35E', seg(v, M['continua'] - 0.35, 0.4)), 0, -10 * E(pout), op=1 - pout)
    # regra simples: o semáforo aparece e acende em sequência
    ps = seg(v, M['decidir'] - 0.15, 0.45)
    if ps > 0:
        seq = [('g', M['regra'] - 0.25), ('y', M['simples'] - 0.1), ('r', M['simples'] + 0.45)]
        lit = None; pl = 0
        for key, tt in seq:
            if v >= tt: lit, pl = key, seg(v, tt, 0.25)
        top, h = 356, 150
        s += grp(semaforo(268, top, h, lit, pl, v), 0, 0, B(ps), ox=268, oy=top + h)
    return s


# ------------------------------------------------------------------ cenas 2 a 4: verde, amarelo, vermelho
PX_, PY_, PW_, PH_ = 62, 258, 236, 150
SEM_CX, SEM_TOP, SEM_H = 100, 270, 126
CHX, CHG, CHS = 222, 394, 0.40


def _pV(v):
    return dict(k=1, T=0.62, Lland=36, Lpush=50, lift=44, heel=8, vel=360)


def _pA(v):
    f = seg(v, M['pe'] - 0.1, 0.9)
    return dict(k=1, T=lerp(0.62, 0.74, f), Lland=lerp(36, 24, f), Lpush=lerp(50, 34, f), lift=lerp(44, 26, f), heel=8, vel=lerp(360, 190, f))


PV = Passada(M['verde'] - 1.0, M['amarelo'] + 0.5, _pV)
PA = Passada(M['amarelo'] - 1.0, M['vermelho'] + 0.5, _pA)


def painel_luz(v, lit, t_lit, inner, fill):
    s = semaforo(SEM_CX, SEM_TOP, SEM_H, lit, seg(v, t_lit, 0.3), v, sombra=False)
    s += seta_luz(SEM_CX + 30, luz_y(SEM_TOP, SEM_H, lit), seg(v, t_lit + 0.15, 0.3), v)
    return painel(PX_, PY_, PW_, PH_, s + inner, fill, cid='pl' + lit)


def cena2(t, v):
    V = M['verde']
    s = cartao('Verde', LUZ['g'], seg(v, V, 0.35), v)
    g = chao_corre(132, 292, CHG, PV.dist(v) * CHS, col=AZUL)
    g += corredor(PV, v, CHX, CHG, CHS, gordo=False, cara='feliz')
    s += painel_luz(v, 'g', V - 0.05, g, BOX_VD)
    s += linhas(440, ['Nenhum incômodo, ou', 'só cansaço muscular.'], v, M['nenhum'] - 0.1, step=0.55)
    s += pill_dot(180, 568, 'Segue o plano normalmente.', 14, LUZ['g'], seg(v, M['segue'] - 0.1, 0.45))
    return s


def cena3(t, v):
    A = M['amarelo']
    s = cartao('Amarelo', LUZ['y'], seg(v, A, 0.35), v)
    g = chao_corre(132, 292, CHG, PA.dist(v) * CHS, col=AZUL)
    g += corredor(PA, v, CHX, CHG, CHS, gordo=False, cara='feliz' if v < M['observa'] - 0.2 else 'firme')
    s += painel_luz(v, 'y', A - 0.05, g, BOX_AM)
    o1 = troca(v, M['o_prox'] - 0.05)
    s += linhas(440, ['Incomodou um pouco', 'e passou.'], v, M['incomodou'] - 0.1, op=o1, step=0.55)
    s += linhas(440, ['O próximo treino fica', 'mais leve e você observa.'], v, M['o_prox'], step=0.9)
    s += pill_dot(180, 568, 'Pé no freio', 15, LUZ['y'], seg(v, M['pe'] - 0.1, 0.45))
    return s


def cena4(t, v):
    R_ = M['vermelho']
    s = cartao('Vermelho', LUZ['r'], seg(v, R_, 0.35), v)
    senta = M['para2'] - 0.05
    if v < senta:
        body = P.parado(v, cara='dor', gordo=False, curva=0.35, mao=0.0, outra='joelho')
        g = f'<g transform="translate({CHX} {CHG}) scale({CHS})">{body}</g>'
    else:
        ps = seg(v, senta, 0.35)
        body = sentado(v, cara='calmo')
        g = grp(f'<g transform="translate({CHX - 8} {CHG}) scale({CHS})">{body}</g>', 0, 0, 0.9 + 0.1 * B(ps), ox=CHX, oy=CHG)
        g += grp(zz(CHX + 34, CHG - 66, v), op=seg(v, senta + 0.6, 0.4))
    s += painel_luz(v, 'r', R_ - 0.05, g, BOX_RS)
    o1 = troca(v, M['se'] - 0.1)
    s += linhas(440, ['Dor forte, que muda o', 'jeito de pisar ou piora', 'no dia seguinte.'], v, M['dor'] - 0.1, op=o1, step=0.85)
    s += linhas(450, ['Se não passar, procura', 'um profissional.'], v, M['se'] - 0.05, step=0.6)
    s += pill_dot(180, 568, 'Para, descansa', 15, LUZ['r'], seg(v, M['para2'] - 0.1, 0.45))
    return s


# ------------------------------------------------------------------ cena 5: o app pergunta (tela real do check-in)
def opcao(x, y, w, h, dot, b, sp, on=0.0):
    fill = BRANCO
    s = f'<rect x="{x + 2:.2f}" y="{y + 2:.2f}" width="{w:.2f}" height="{h:.2f}" rx="9" fill="{AZUL}"/>'
    s += f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="9" fill="{fill}" stroke="{AZUL}" stroke-width="1.8"/>'
    if on > 0:
        s += f'<rect x="{x + 0.9:.2f}" y="{y + 0.9:.2f}" width="{w - 1.8:.2f}" height="{h - 1.8:.2f}" rx="8" fill="#FFF1C2" opacity="{on:.3f}"/>'
    s += f'<circle cx="{x + 15:.2f}" cy="{y + h / 2:.2f}" r="5.6" fill="{dot}" stroke="{AZUL}" stroke-width="1.8"/>'
    s += text(x + 28, y + h / 2 - 1.5, b, 8.6, 800, AZUL, 'start', -0.01)
    s += text(x + 28, y + h / 2 + 9.5, sp, 6.8, 400, '#34479A', 'start', 0)
    return s


def tela_checkin(sx, sy, sw_, sh_, v, t):
    s = f'<rect x="{sx}" y="{sy}" width="{sw_}" height="{sh_}" fill="{CREME}"/>'
    cx = sx + sw_ / 2
    s += art('joelho', cx - 40, sy + 30, 80, 96, t)
    # eyebrow
    eb = 'SEMÁFORO DA DOR'
    ew = tw(eb, 5.8, 800, 0.12) + 14
    s += f'<rect x="{cx - ew / 2:.2f}" y="{sy + 136:.2f}" width="{ew:.2f}" height="12" rx="6" fill="{AZUL}"/>'
    s += text(cx, sy + 144.2, eb, 5.8, 800, CREME, 'middle', 0.12)
    s += text(cx, sy + 170, 'Doeu alguma coisa?', 13, 800, AZUL, 'middle', -0.03)
    s += text(cx, sy + 184, 'Assim eu ajusto o próximo treino.', 7, 600, '#34479A', 'middle', -0.01)
    ow = sw_ - 26
    tap = M['corpo'] - 0.05
    on = E(seg(v, tap + 0.12, 0.25))
    sc1 = 1 - 0.04 * math.sin(math.pi * seg(v, tap, 0.25))
    s += grp(opcao(sx + 13, sy + 200, ow, 38, '#22B35E', 'Nada, tudo certo', 'Só o cansaço normal', on), 0, 0, sc1, ox=cx, oy=sy + 219)
    s += opcao(sx + 13, sy + 248, ow, 38, VERMELHO, 'Doeu', 'Em algum lugar')
    # toque
    pt = seg(v, tap - 0.35, 0.35)
    if 0 < pt and v < tap + 0.9:
        fx, fy = sx + 13 + ow * 0.62, sy + 222
        rip = seg(v, tap, 0.5)
        if rip > 0:
            s += f'<circle cx="{fx:.2f}" cy="{fy:.2f}" r="{6 + 16 * E(rip):.2f}" fill="{AZUL}" opacity="{0.25 * (1 - rip):.3f}"/>'
        s += f'<circle cx="{fx:.2f}" cy="{fy:.2f}" r="7" fill="{AZUL}" opacity="{0.35 * cl(pt * 2) * (1 - seg(v, tap + 0.5, 0.4)):.3f}"/>'
    return s


def celular(cx, cy, sc, t, v, W_=168, H_=320):
    if sc <= 0.001: return ''
    x0, y0 = -W_ / 2, -H_ / 2
    BZ = 4.5
    s = rrect(x0, y0, W_, H_, 26, '#10183A', NOITE, 2, (5, 6))
    sx, sy, sw_, sh_ = x0 + BZ, y0 + BZ, W_ - 2 * BZ, H_ - 2 * BZ
    s += f'<clipPath id="cel"><rect x="{sx}" y="{sy}" width="{sw_}" height="{sh_}" rx="22"/></clipPath>'
    s += f'<g clip-path="url(#cel)">{tela_checkin(sx, sy, sw_, sh_, v, t)}</g>'
    s += f'<rect x="{-22}" y="{y0 + 9}" width="44" height="7" rx="3.5" fill="#10183A"/>'
    return grp(s, cx, cy, sc)


def cena5(t, v):
    s = ''
    pc = seg(v, M['app'] - 0.15, 0.5)
    s += celular(180, 368, B(pc), t, v)
    s += pill_dot(180, 568, 'O treino seguinte já se ajusta.', 13, LUZ['g'], seg(v, M['treino_seg'] - 0.2, 0.45))
    return s


# ------------------------------------------------------------------ cena 6: salva essa regra
def marcador(cx, cy, p):
    if p <= 0: return ''
    s = (f'<path d="M {-11 + 3} {-15 + 4} L {11 + 3} {-15 + 4} L {11 + 3} {16 + 4} L {3} {7 + 4} L {-11 + 3} {16 + 4} Z" fill="{NOITE}"/>'
         f'<path d="M -11 -15 L 11 -15 L 11 16 L 0 7 L -11 16 Z" fill="{AMARELO_C}" stroke="{NOITE}" stroke-width="2.6" stroke-linejoin="round"/>')
    return grp(s, cx, cy, B(p), rot=8 * (1 - E(p)))


def cena6(t, v):
    S_ = M['salva']
    s = cartao('Salva essa regra', None, 1, v)
    rows = [('g', 'Segue o plano'), ('y', 'Pé no freio'), ('r', 'Para, descansa')]
    for i, (key, lab) in enumerate(rows):
        p = seg(v, S_ + 0.15 + i * 0.22, 0.35)
        if p <= 0: continue
        y = 306 + i * 70
        row = (f'<circle cx="92" cy="{y}" r="14" fill="{LUZ[key]}" stroke="{AZUL}" stroke-width="2.6"/>'
               f'<circle cx="92" cy="{y}" r="9.5" fill="none" stroke="{BRANCO}" stroke-width="2.4"/>'
               + text(118, y + 6, lab, 18, 800, AZUL, 'start', -0.03))
        s += grp(row, 14 * (1 - E(p)), 0, op=cl(p * 2))
    s += marcador(300, 214, seg(v, S_ - 0.1, 0.45))
    s += pill_dot(180, 568, 'pro próximo treino.', 15, None, seg(v, w_('pro') - 0.15, 0.4))
    return s


# ------------------------------------------------------------------ fecho
def opcao_fecho(cy, label, p, w=196):
    if p <= 0: return ''
    h = 40
    s = rrect(-w / 2, -h / 2, w, h, 14, BRANCO, NOITE, 3, (4, 5))
    s += f'<circle cx="{-w / 2 + 22}" cy="0" r="8" fill="{BRANCO}" stroke="{AZUL}" stroke-width="2.6"/>'
    s += text(-w / 2 + 40, 5.6, label, 16, 800, AZUL, 'start', -0.02)
    return grp(s, 180, cy, B(p))


def fecho(t, v):
    s = logo(180, 84, 38, DEST, TINTA, t=v, t0=FECHO + 0.05)
    s += title(180, 244, [[('Corre', TINTA), ('no', TINTA), ('ritmo', DEST)], [('do', TINTA), ('seu', TINTA), ('corpo.', TINTA)]],
               25, v, M['corre'] - 0.05, 0.18)
    pe = seg(v, FIM + 0.05, 0.35)
    s += grp(text(180, 352, 'E você?', 17, 800, DEST, 'middle', -0.03), 0, 8 * (1 - E(pe)), op=cl(pe * 1.8))
    s += opcao_fecho(392, 'Vou testar', seg(v, FIM + 0.25, 0.4))
    s += opcao_fecho(442, 'Já faço isso', seg(v, FIM + 0.4, 0.4))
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
    tb = FIM + 0.7
    pb = seg(v, tb, 0.5)
    pulse = 1 + 0.035 * max(0, math.sin((v - tb - 0.6) * 4.2)) if v > tb + 0.6 else 1
    if pb > 0:
        s += grp(bt, 180, 506, B(pb) * pulse)
    return s


FUN = {'s1': cena1, 's2': cena2, 's3': cena3, 's4': cena4, 's5': cena5, 's6': cena6, 'fecho': fecho}


def mini(op=1.0, dy=0.0, kind='A'):
    if op <= 0: return ''
    return f'<g opacity="{op:.3f}">{logo(180, 96 + dy, 23, DEST if kind == "A" else AZUL, TINTA, sw=2)}</g>'


def mini_state(v):
    pin = seg(v, M['verde'] + 0.05, 0.4)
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
