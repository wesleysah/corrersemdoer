"""Desenhos novos do motion da respiração: Fortão falando, de mão espalmada e de mão na barriga, corte do peito
(traqueia, pulmões, diafragma), fluxo do ar em bolinhas, pulmãozinho, pegadas e velocímetro.
Coordenadas do Fortão iguais ao fortao.py: chão y=0, cabeça (0,-240) r50, traço azul #2547B5."""
import math, sys
sys.path.insert(0, '/home/user/resp/tools')
from lib import *
import fortao as F
import base as Bs
import pecas as P

AZ = F.AZ
_FCAB = F.cabeca
PELE, PELE2 = F.PELE, F.PELE2
PULMAO, PULMAO2 = '#FF9BAE', '#FFC9D3'     # pulmão (rosa do app) e o lado vazio
AR = '#62B8EE'                             # ar dentro do pulmão (céu)
DIAF = '#FF6B2C'                           # diafragma (laranja vivo)


# ------------------------------------------------------------------ cabeça do Fortão com boca que fala e nariz
_BOCA_FELIZ = (f'<path d="M -15 -224 Q 0 -204 15 -224 Z" fill="{AZ}" stroke="{AZ}" stroke-width="3" stroke-linejoin="round"/>'
               f'<path d="M -10 -222 L 10 -222" stroke="#fff" stroke-width="4"/>')


def boca(o, tipo='fala'):
    """o: 0 fechada (sorriso) .. 1 bem aberta."""
    if tipo == 'sopro':     # soltando o ar pela boca: biquinho redondo
        r = 4 + 3 * o
        return f'<ellipse cx="0" cy="-216" rx="{r:.2f}" ry="{r * 1.15:.2f}" fill="{AZ}"/>'
    if tipo == 'puxa':      # puxando o ar pela boca e nariz: boca entreaberta
        return (f'<path d="M -11 -221 Q 0 {-217 + 9 * o:.2f} 11 -221 Q 0 -224 -11 -221 Z" fill="{AZ}" stroke="{AZ}" stroke-width="3" stroke-linejoin="round"/>')
    if o < 0.12:
        return f'<path d="M -14 -223 Q 0 -211 14 -223" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
    d = 5 + 15 * o
    return (f'<path d="M -14 -224 Q 0 {-224 + 2 * d:.2f} 14 -224 Z" fill="{AZ}" stroke="{AZ}" stroke-width="3" stroke-linejoin="round"/>'
            f'<path d="M -9 -222.5 L 9 -222.5" stroke="#fff" stroke-width="3.4"/>')


NARIZ = f'<path d="M -4 -231 Q 0 -226 4 -231" stroke="{AZ}" stroke-width="3.2" fill="none" stroke-linecap="round"/>'


def cabeca(o=0.0, tipo='fala', olhos='abertos', nariz=True):
    s = _FCAB('feliz').replace(_BOCA_FELIZ, '')
    if olhos == 'fechados':   # troca os olhos abertos por arquinhos (respirando fundo, curtindo)
        import re
        s = re.sub(r'<ellipse cx="-?15" cy="-240"[^>]*/><circle[^>]*/>', '', s)
        s += (f'<path d="M -22 -238 Q -15 -245 -8 -238" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
              f'<path d="M 8 -238 Q 15 -245 22 -238" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round"/>')
    if nariz: s += NARIZ
    return s + boca(o, tipo)


# ------------------------------------------------------------------ Fortão de corpo inteiro (cena 1)
def fortao_para(o=0.0, mao_up=1.0, v=0.0):
    """de frente, braço direito (da tela) levantado com a palma para a frente: 'Para.'"""
    s = F.sombra()
    for d in (-1, 1):
        s += F.membro([(14 * d, -96), (15 * d, -16)], PELE, 27, 19)
    s += F.tenis_frente(-14, -1) + F.tenis_frente(14, 1)
    s += F.membro([(-38, -182), (-50, -146), (-50, -116)], PELE, 29, 21) + F.mao(-50, -116)
    s += F.tronco() + F.short()
    # braço levantado (desenhado por cima do tronco, ao lado do corpo)
    el = (lerp(50, 70, mao_up), lerp(-146, -170, mao_up))
    hd = (lerp(50, 76, mao_up), lerp(-116, -224, mao_up))
    s += F.membro([(38, -182), el, hd], PELE, 29, 21)
    s += palma(hd[0], hd[1], mao_up)
    return s + cabeca(o)


def palma(x, y, p=1.0):
    """mão aberta de frente (palma), 4 dedos e polegar."""
    if p < 0.5: return F.mao(x, y)
    s = ''
    for i, dx in enumerate((-9, -3, 3, 9)):
        L = 15 if i in (1, 2) else 12
        s += (f'<path d="M {x + dx:.2f} {y - 4:.2f} L {x + dx * 1.15:.2f} {y - 4 - L:.2f}" stroke="{AZ}" stroke-width="9" stroke-linecap="round"/>'
              f'<path d="M {x + dx:.2f} {y - 4:.2f} L {x + dx * 1.15:.2f} {y - 4 - L:.2f}" stroke="{PELE}" stroke-width="4.5" stroke-linecap="round"/>')
    s += (f'<path d="M {x - 12:.2f} {y + 3:.2f} L {x - 20:.2f} {y - 6:.2f}" stroke="{AZ}" stroke-width="9" stroke-linecap="round"/>'
          f'<path d="M {x - 12:.2f} {y + 3:.2f} L {x - 20:.2f} {y - 6:.2f}" stroke="{PELE}" stroke-width="4.5" stroke-linecap="round"/>')
    s += f'<rect x="{x - 13:.2f}" y="{y - 9:.2f}" width="26" height="20" rx="9" fill="{PELE}" stroke="{AZ}" stroke-width="4"/>'
    return s


# ------------------------------------------------------------------ corte do peito (cenas 2 e 3)
def tronco_corte(barriga=0.0):
    """peito e barriga de fora, sem medalhas (é o desenho explicativo). barriga 0..1 enche a parte de baixo."""
    b = 6 * barriga
    s = (f'<path d="M -38 -190 Q -38 -206 -22 -206 L 22 -206 Q 38 -206 38 -190 '
         f'C {38 + b * 0.3:.2f} -160 {33 + b:.2f} -146 {33 + b:.2f} -128 Q {32 + b * 0.6:.2f} -114 20 -114 L -20 -114 '
         f'Q {-32 - b * 0.6:.2f} -114 {-33 - b:.2f} -128 C {-33 - b:.2f} -146 {-38 - b * 0.3:.2f} -160 -38 -190 Z" '
         f'fill="{PELE}" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>')
    # umbigo
    s += f'<path d="M -2 {-121 + b * 0.2:.2f} Q 0 {-118 + b * 0.2:.2f} 2 {-121 + b * 0.2:.2f}" stroke="{AZ}" stroke-width="2.6" fill="none" stroke-linecap="round" opacity=".7"/>'
    return s


def _lobo(d):
    """um pulmão (d=-1 esquerda da tela, d=+1 direita)."""
    pts = [(-5, -191), (-14, -197), (-33, -188), (-34, -160), (-35, -143), (-29, -136), (-19, -138),
           (-9, -140), (-5, -147), (-5, -158)]
    m = lambda x, y: (x * -d if d > 0 else x, y)
    p = [m(*q) for q in pts]
    return (f'M {p[0][0]} {p[0][1]} C {p[1][0]} {p[1][1]} {p[2][0]} {p[2][1]} {p[3][0]} {p[3][1]} '
            f'C {p[4][0]} {p[4][1]} {p[5][0]} {p[5][1]} {p[6][0]} {p[6][1]} '
            f'C {p[7][0]} {p[7][1]} {p[8][0]} {p[8][1]} {p[9][0]} {p[9][1]} Z')


PULMAO_TOPO, PULMAO_BASE = -197, -136


def pulmoes(cheio=0.0, nivel=1.0, glow=0.0, uid='a', sc_resp=None, ar=AR):
    """dois pulmões. cheio 0..1 = quanto ar entrou (o céu sobe de baixo... ou desce de cima até 'nivel').
    nivel: até onde o ar chega (1 = pulmão inteiro, 0.35 = só em cima, como o Sonhador)."""
    if sc_resp is None: sc_resp = 0.9 + 0.1 * cheio
    s = ''
    y_ar = PULMAO_TOPO + (PULMAO_BASE - PULMAO_TOPO) * nivel * cheio
    for d in (-1, 1):
        dp = _lobo(d)
        cid = f'pl{uid}{"e" if d < 0 else "d"}'
        g = ''
        if glow > 0:
            g += f'<path d="{dp}" fill="none" stroke="{AMARELO_C}" stroke-width="12" stroke-linejoin="round" opacity="{0.85 * glow:.3f}"/>'
        g += f'<clipPath id="{cid}"><path d="{dp}"/></clipPath>'
        g += f'<path d="{dp}" fill="{PULMAO2}"/>'
        if cheio > 0.01:
            g += f'<rect x="-40" y="{PULMAO_TOPO - 4}" width="80" height="{y_ar - PULMAO_TOPO + 4:.2f}" fill="{ar}" clip-path="url(#{cid})"/>'
            g += f'<path d="M -40 {y_ar:.2f} L 40 {y_ar:.2f}" stroke="{BRANCO}" stroke-width="2.4" clip-path="url(#{cid})" opacity=".9"/>'
        # brônquios (galhos) por dentro
        x0 = 5 * d
        g += (f'<path d="M {x0} -182 Q {17 * d} -176 {22 * d} -160 M {16 * d} -175 L {27 * d} -170 M {20 * d} -165 L {12 * d} -152" '
              f'stroke="{PULMAO}" stroke-width="3" fill="none" stroke-linecap="round" opacity=".95"/>')
        g += f'<path d="{dp}" fill="none" stroke="{AZ}" stroke-width="3.4" stroke-linejoin="round"/>'
        oy = -191
        s += f'<g transform="translate({5 * d} {oy}) scale({sc_resp:.4f}) translate({-5 * d} {-oy})">{g}</g>'
    return s


def traqueia(p=1.0):
    """tubo do pescoço até os pulmões, com anéis."""
    if p <= 0: return ''
    y0, y1 = -198, -181
    s = (f'<path d="M 0 {y0} L 0 {y1} M 0 {y1} Q -3 -178 -6 -176 M 0 {y1} Q 3 -178 6 -176" stroke="{AZ}" stroke-width="11" fill="none" stroke-linecap="round"/>'
         f'<path d="M 0 {y0} L 0 {y1} M 0 {y1} Q -3 -178 -6 -176 M 0 {y1} Q 3 -178 6 -176" stroke="{BRANCO}" stroke-width="5.4" fill="none" stroke-linecap="round"/>')
    for yy in (-195, -190, -185):
        s += f'<path d="M -3.2 {yy} L 3.2 {yy}" stroke="{AZ}" stroke-width="1.6" stroke-linecap="round" opacity=".55"/>'
    return f'<g opacity="{cl(p * 2):.3f}">{s}</g>'


def diafragma(desce=0.0, op=1.0, glow=0.0):
    """arco embaixo dos pulmões. desce 0 (relaxado, arco alto) .. 1 (puxou: achata e desce)."""
    if op <= 0: return ''
    y = lerp(-136, -125, desce)
    dome = lerp(20, 7, desce)
    d = f'M -34 {y:.2f} Q 0 {y - 2 * dome:.2f} 34 {y:.2f}'
    s = ''
    if glow > 0:
        s += f'<path d="{d}" stroke="{AMARELO_C}" stroke-width="15" fill="none" stroke-linecap="round" opacity="{0.6 * glow:.3f}"/>'
    s += (f'<path d="{d}" stroke="{AZ}" stroke-width="9" fill="none" stroke-linecap="round"/>'
          f'<path d="{d}" stroke="{DIAF}" stroke-width="4.6" fill="none" stroke-linecap="round"/>')
    return f'<g opacity="{op:.3f}">{s}</g>'


def braco_barriga(d=1, p=1.0):
    """braço (lado d) com a mão pousada na barriga."""
    sh = (38 * d, -182)
    el = (lerp(50, 52, p) * d, lerp(-146, -150, p))
    hd = (lerp(50, 16, p) * d, lerp(-116, -126, p))
    return F.membro([sh, el, hd], PELE, 29, 21) + F.mao(hd[0], hd[1], r=11)


def busto(o=0.0, tipo='fala', barriga=0.0, cheio=0.0, nivel=1.0, diaf=None, glow_p=0.0, glow_d=0.0,
          mao_barriga=0.0, traq=1.0, uid='a', olhos='abertos', corte=1.0):
    """Fortão da cintura para cima com o 'corte' do peito: pulmões, traqueia, diafragma."""
    s = ''
    # braço esquerdo (tela) solto, atrás do tronco
    s += F.membro([(-38, -182), (-50, -146), (-50, -116)], PELE, 29, 21) + F.mao(-50, -116)
    if mao_barriga <= 0:
        s += F.membro([(38, -182), (50, -146), (50, -116)], PELE, 29, 21) + F.mao(50, -116)
    s += F.short()
    s += tronco_corte(barriga)
    if corte > 0:
        g = traqueia(traq) + pulmoes(cheio, nivel, glow_p, uid)
        if diaf is not None:
            g += diafragma(diaf, 1.0, glow_d)
        s += f'<g opacity="{cl(corte):.3f}">{g}</g>'
    if mao_barriga > 0:
        s += braco_barriga(1, mao_barriga)
    s += cabeca(o, tipo, olhos)
    return s


# ------------------------------------------------------------------ fluxo do ar (bolinhas em curvas)
def bez(p0, p1, p2, p3, u):
    a = 1 - u
    return (a ** 3 * p0[0] + 3 * a * a * u * p1[0] + 3 * a * u * u * p2[0] + u ** 3 * p3[0],
            a ** 3 * p0[1] + 3 * a * a * u * p1[1] + 3 * a * u * u * p2[1] + u ** 3 * p3[1])


def caminho(curva, n=36, ate=1.0, de=0.0):
    pts = [bez(*curva, de + (ate - de) * i / n) for i in range(n + 1)]
    return 'M ' + ' L '.join(f'{x:.2f} {y:.2f}' for x, y in pts)


def faixa_ar(curva, p, largura, op=1.0):
    """o 'cano' de ar desenhado aos poucos (como o vaso do roteiro 8), em branco com contorno."""
    if p <= 0 or op <= 0: return ''
    d = caminho(curva, 40, E(p))
    return (f'<g opacity="{op:.3f}"><path d="{d}" fill="none" stroke="{AZ}" stroke-width="{largura + 4.5}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{BRANCO}" stroke-width="{largura}" stroke-linecap="round" stroke-linejoin="round"/></g>')


def bolinhas(curva, v, vel, n, r, op=1.0, sentido=1, cor=AZUL, fase=0.0, ate=1.0):
    """bolinhas de ar correndo pela curva (sentido -1 = saindo)."""
    if op <= 0: return ''
    s = ''
    for i in range(n):
        q = ((v * vel + i / n + fase) % 1)
        u = q if sentido > 0 else 1 - q
        u *= ate
        x, y = bez(*curva, u)
        o = cl(min(q, 1 - q) * 7) * op
        s += f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{cor}" stroke="{BRANCO}" stroke-width="1.4" opacity="{o:.3f}"/>'
    return s


# curvas no sistema do Fortão
C_NARIZ = ((-128, -221), (-80, -221), (-36, -223), (0, -228))     # entra pelo nariz, vindo da esquerda
C_BOCA = ((128, -208), (80, -208), (40, -214), (4, -215))         # entra pela boca, vindo da direita
C_DESCE = ((0, -222), (0, -212), (0, -200), (0, -184))            # da boca/nariz até o fim da traqueia
C_PE = ((0, -184), (-6, -178), (-14, -172), (-18, -162))          # galho esquerdo
C_PD = ((0, -184), (6, -178), (14, -172), (18, -162))             # galho direito


# ------------------------------------------------------------------ peças pequenas
def pulmaozinho(cx, cy, sc, cheio, uid, nivel=1.0, glow=0.0, bolha=False):
    """os dois pulmões soltos (ícone), com o tubo em cima. bolha: círculo creme atrás."""
    inner = ''
    if bolha:
        inner += (f'<circle cx="4" cy="-163" r="50" fill="{NOITE}"/><circle cx="0" cy="-168" r="50" fill="{CREME}" stroke="{NOITE}" stroke-width="3.4"/>')
    inner += traqueia(1.0) + pulmoes(cheio, nivel, glow, uid, 1.0)
    return f'<g transform="translate({cx:.2f} {cy:.2f}) scale({sc:.4f}) translate(0 167)">{inner}</g>'


def pegada(x, y, sc, rot, fill, op=1.0):
    s = (f'<ellipse cx="0" cy="3" rx="9" ry="14" fill="{fill}" stroke="{NOITE}" stroke-width="2.6"/>'
         f'<ellipse cx="0" cy="-15" rx="6.2" ry="6" fill="{fill}" stroke="{NOITE}" stroke-width="2.6"/>')
    return f'<g opacity="{op:.3f}" transform="translate({x:.2f} {y:.2f}) rotate({rot:.2f}) scale({sc:.4f})">{s}</g>'


def velocimetro(cx, cy, r, val, op=1.0, label='velocidade'):
    """meia-lua de 3 faixas (verde, amarelo, vermelho) com ponteiro. val 0..1."""
    if op <= 0: return ''
    s = ''
    s += f'<path d="M {cx - r - 3:.2f} {cy + 4:.2f} A {r + 3} {r + 3} 0 0 1 {cx + r + 3:.2f} {cy + 4:.2f} Z" fill="{NOITE}" transform="translate(4 5)"/>'
    s += f'<path d="M {cx - r - 3:.2f} {cy + 4:.2f} A {r + 3} {r + 3} 0 0 1 {cx + r + 3:.2f} {cy + 4:.2f} Z" fill="{BRANCO}" stroke="{NOITE}" stroke-width="3"/>'
    cores = (VERDE, AMARELO, VERMELHO)
    rr = r - 9
    for i, c in enumerate(cores):
        a0, a1 = math.pi * (1 - i / 3), math.pi * (1 - (i + 1) / 3)
        x0, y0 = cx + rr * math.cos(a0), cy - rr * math.sin(a0)
        x1, y1 = cx + rr * math.cos(a1), cy - rr * math.sin(a1)
        s += f'<path d="M {x0:.2f} {y0:.2f} A {rr} {rr} 0 0 1 {x1:.2f} {y1:.2f}" stroke="{c}" stroke-width="10" fill="none"/>'
    a = math.pi * (1 - cl(val))
    nx, ny = cx + (rr - 4) * math.cos(a), cy - (rr - 4) * math.sin(a)
    s += f'<path d="M {cx:.2f} {cy:.2f} L {nx:.2f} {ny:.2f}" stroke="{NOITE}" stroke-width="4.4" stroke-linecap="round"/>'
    s += f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="5.5" fill="{NOITE}"/>'
    return f'<g opacity="{op:.3f}">{s}</g>'


def tag_seta(x, y, label, p, to=None, fill=BRANCO, size=12, color=AZUL, lc=NOITE):
    """etiqueta com linha pontilhada apontando (igual ao roteiro 8)."""
    if p <= 0: return ''
    s = ''
    if to is not None:
        lp = E(seg(p, 0.25, 0.75))
        ex, ey = lerp(x, to[0], lp), lerp(y, to[1], lp)
        s += f'<path d="M {x:.2f} {y:.2f} L {ex:.2f} {ey:.2f}" stroke="{lc}" stroke-width="2.4" stroke-linecap="round" stroke-dasharray="1 5"/>'
        if lp > 0.98:
            s += f'<circle cx="{to[0]:.2f}" cy="{to[1]:.2f}" r="3.6" fill="{lc}"/>'
    pl, _ = pill(0, 0, label, size, fill, color, 800, 2.5, (3, 4))
    s += grp(pl, x, y, B(p))
    return s


# ------------------------------------------------------------------ rostos novos do Sonhador
_cab_orig = Bs._cabeca
_extra_orig = P.cara_extra


def _extra(cara):
    if cara == 'bochecha':    # boca fechada, bochecha cheia (só pelo nariz)
        return (f'<circle cx="-15" cy="-240" r="5" fill="{AZ}"/><circle cx="15" cy="-240" r="5" fill="{AZ}"/>'
                f'<circle cx="-30" cy="-220" r="13" fill="#F7A98A" stroke="{AZ}" stroke-width="2.6"/>'
                f'<circle cx="30" cy="-220" r="13" fill="#F7A98A" stroke="{AZ}" stroke-width="2.6"/>'
                f'<path d="M -7 -216 L 7 -216" stroke="{AZ}" stroke-width="4.5" stroke-linecap="round"/>')
    if cara == 'alivio':      # olhos fechados, boca aberta soltando 'aaah'
        return (f'<path d="M -22 -238 Q -15 -245 -8 -238" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
                f'<path d="M 8 -238 Q 15 -245 22 -238" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
                f'<ellipse cx="0" cy="-214" rx="10" ry="12" fill="{AZ}"/>')
    if cara == 'ofegante':    # olhos apertados, boca aberta (sem fôlego)
        return (f'<path d="M -23 -246 L -10 -240 L -23 -234" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<path d="M 23 -246 L 10 -240 L 23 -234" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<ellipse cx="0" cy="-214" rx="9" ry="11" fill="{AZ}"/>')
    return _extra_orig(cara)


def _cab(cara='feliz', suor=0.0, gordo=False, v=0.0, mara=False):
    if cara in ('bochecha', 'alivio', 'ofegante'):
        return _cab_orig('nenhuma', suor, gordo, v, mara) + _extra(cara)
    return _cab_orig(cara, suor, gordo, v, mara)


Bs._cabeca = _cab
P.cara_extra = _extra


def assobio(x, y, v, op=1.0):
    """o nariz assobiando: dois tracinhos curvos saindo e sumindo."""
    if op <= 0: return ''
    s = ''
    for i in range(2):
        q = (v * 1.6 + i * 0.5) % 1
        xx = x + 10 + 16 * q
        s += (f'<path d="M {xx:.2f} {y - 4 - 3 * i:.2f} q 5 -4 10 0 q 5 4 10 0" stroke="{BRANCO}" stroke-width="2.6" fill="none" '
              f'stroke-linecap="round" opacity="{op * math.sin(math.pi * q):.3f}"/>')
    return s
