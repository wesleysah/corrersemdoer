"""Lampião (v1) no estilo da turma do Correr Sem Doer.
Mesmo sistema do base.boneco e do fortao.py: chão em y=0, quadril em x=0, cabeça em (0,-240) r 50,
traço azul #2547B5 4 px, membros em traço duplo, cores chapadas, desenho espelhado em x.
Chapéu de couro de meia-lua com estrela, óculos redondos, lenço vermelho, roupa cáqui,
dois bornais bordados cruzados, alpercata. Sem arma nenhuma."""
import math, sys
sys.path.insert(0, '/home/user/calor/tools')
from lib import cl, lerp, IO
import base as Bs

AZ = '#2547B5'
PELE, PELE2 = '#C98B5E', '#B47A50'        # pele morena (braço e perna de trás um tom abaixo)
CAB = '#3B2414'                          # cabelo escuro
COURO, COURO2, COURO3 = '#9A6233', '#7A4A22', '#B97A43'
OURO, OURO2 = '#F6C431', '#D99A12'
CAQUI, CAQUI2 = '#CDAE72', '#B39458'
LENCO = '#EE3B2E'
BORDA = ('#EE3B2E', '#22B35E', '#FFE14A')


def membro(pts, cor, wo, wi):
    d = 'M ' + ' L '.join(f'{x:.2f} {y:.2f}' for x, y in pts)
    return (f'<path d="{d}" stroke="{AZ}" stroke-width="{wo}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" stroke="{cor}" stroke-width="{wi}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')


def mao(x, y, cor=PELE, r=10):
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{cor}" stroke="{AZ}" stroke-width="4"/>'


def estrela(cx, cy, r, ri, cor=OURO, sw=3):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else ri
        pts.append(f'{cx + math.cos(a) * rr:.2f},{cy + math.sin(a) * rr:.2f}')
    return f'<polygon points="{" ".join(pts)}" fill="{cor}" stroke="{AZ}" stroke-width="{sw}" stroke-linejoin="round"/>'


def chapeu():
    """chapéu de couro de cangaceiro visto de frente: a aba da frente virada para cima em meia-lua,
    estrela dourada no meio, moedinhas na borda e o friso do couro. Origem: centro da cabeça."""
    s = (  # aba de trás aparecendo dos lados
        f'<path d="M -84 -250 Q -60 -268 0 -270 Q 60 -268 84 -250 Q 60 -256 0 -258 Q -60 -256 -84 -250 Z" fill="{COURO2}" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>'
        # meia-lua da frente
        f'<path d="M -92 -254 Q -98 -338 0 -356 Q 98 -338 92 -254 Q 50 -276 0 -278 Q -50 -276 -92 -254 Z" fill="{COURO}" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>'
        # friso de couro acompanhando a borda
        f'<path d="M -78 -262 Q -82 -326 0 -342 Q 82 -326 78 -262" fill="none" stroke="{COURO3}" stroke-width="5" stroke-linecap="round"/>'
        f'<path d="M -78 -262 Q -82 -326 0 -342 Q 82 -326 78 -262" fill="none" stroke="{COURO2}" stroke-width="2" stroke-dasharray="5 6" stroke-linecap="round"/>')
    # moedinhas ao longo da aba, simétricas
    for t in (0.18, 0.34, 0.66, 0.82):
        # ponto na curva quadrática da borda interna
        x = (1 - t) ** 2 * -78 + 2 * (1 - t) * t * 0 + t ** 2 * 78
        y = (1 - t) ** 2 * -262 + 2 * (1 - t) * t * -390 + t ** 2 * -262
        s += f'<circle cx="{x:.2f}" cy="{y + 10:.2f}" r="5.5" fill="{OURO}" stroke="{AZ}" stroke-width="2.4"/>'
    s += estrela(0, -306, 21, 9)
    return s


def cabeca(cara='bravo', chapeu_on=True, suor=0.0):
    s = (f'<path d="M -46 -258 Q -58 -226 -50 -198 L -38 -204 Q -44 -228 -36 -252 Z" fill="{CAB}" stroke="{AZ}" stroke-width="3.4" stroke-linejoin="round"/>'
         f'<path d="M 46 -258 Q 58 -226 50 -198 L 38 -204 Q 44 -228 36 -252 Z" fill="{CAB}" stroke="{AZ}" stroke-width="3.4" stroke-linejoin="round"/>'
         f'<circle cx="0" cy="-240" r="50" fill="{PELE}" stroke="{AZ}" stroke-width="4"/>')
    if not chapeu_on:   # cabelo escuro curto penteado
        s += f'<path d="M -49 -250 C -48 -300, 48 -300, 49 -250 C 36 -268, 10 -272, 0 -262 C -10 -272, -36 -268, -49 -250 Z" fill="{CAB}" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>'
    s += f'<circle cx="-30" cy="-220" r="8" fill="rgba(232,96,80,{0.55 if suor > 0 else 0.35})"/><circle cx="30" cy="-220" r="8" fill="rgba(232,96,80,{0.55 if suor > 0 else 0.35})"/>'
    # olhos por trás dos óculos
    if cara == 'bravo':
        for d in (-1, 1):
            s += f'<circle cx="{17 * d}" cy="-238" r="4.6" fill="{AZ}"/>'
        s += (f'<path d="M -31 -260 L -8 -253 M 31 -260 L 8 -253" stroke="{CAB}" stroke-width="6" stroke-linecap="round"/>'
              f'<path d="M -12 -214 Q 0 -219 12 -214" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round"/>')
    elif cara == 'cansado':
        s += (f'<path d="M -24 -242 L -12 -237 L -24 -232" stroke="{AZ}" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
              f'<path d="M 24 -242 L 12 -237 L 24 -232" stroke="{AZ}" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
              f'<path d="M -30 -256 L -9 -260 M 30 -256 L 9 -260" stroke="{CAB}" stroke-width="5.5" stroke-linecap="round"/>'
              f'<ellipse cx="0" cy="-211" rx="9" ry="11" fill="{AZ}"/>'
              f'<path d="M -5 -205 Q 0 -201 5 -205" stroke="{LENCO}" stroke-width="3" fill="none" stroke-linecap="round"/>')
    else:  # 'feliz': olhos fechados de alegria e sorriso
        s += (f'<path d="M -24 -236 Q -17 -245 -10 -236" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
              f'<path d="M 10 -236 Q 17 -245 24 -236" stroke="{AZ}" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
              f'<path d="M -31 -258 Q -20 -263 -9 -258 M 31 -258 Q 20 -263 9 -258" stroke="{CAB}" stroke-width="5" fill="none" stroke-linecap="round"/>'
              f'<path d="M -15 -220 Q 0 -200 15 -220 Z" fill="{AZ}" stroke="{AZ}" stroke-width="3" stroke-linejoin="round"/>'
              f'<path d="M -10 -218 L 10 -218" stroke="#fff" stroke-width="4"/>')
    # óculos redondos de aro fino
    s += (f'<circle cx="-17" cy="-238" r="13" fill="rgba(255,255,255,0.28)" stroke="{AZ}" stroke-width="3.4"/>'
          f'<circle cx="17" cy="-238" r="13" fill="rgba(255,255,255,0.28)" stroke="{AZ}" stroke-width="3.4"/>'
          f'<path d="M -4 -240 Q 0 -244 4 -240 M -30 -240 L -48 -246 M 30 -240 L 48 -246" stroke="{AZ}" stroke-width="3" fill="none" stroke-linecap="round"/>'
          f'<path d="M -22 -244 L -18 -248 M 12 -244 L 16 -248" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/>')
    if suor > 0:
        a = cl(suor)
        s += f'<g opacity="{a:.3f}">'
        for x, y, sc_ in ((-60, -226, 1.0), (62, -232, 1.1), (54, -200, 0.8), (-56, -194, 0.75)):
            s += (f'<path transform="translate({x} {y}) scale({sc_})" d="M 0 -14 Q 8 0 0 6 Q -8 0 0 -14 Z" '
                  f'fill="#8CCBEF" stroke="{AZ}" stroke-width="2.6" stroke-linejoin="round"/>')
        s += '</g>'
    if chapeu_on:
        # barbicacho: tira fina de couro passando por baixo do queixo
        s += f'<path d="M -46 -252 Q -40 -196 0 -192 Q 40 -196 46 -252" fill="none" stroke="{COURO2}" stroke-width="3" stroke-linecap="round" opacity="0.9"/>'
        s += f'<g transform="translate(0 -12) scale(0.92) translate(0 {-260*0.08/0.92:.2f})">{chapeu()}</g>'
    return s


def lenco(dy=0.0):
    y = lambda v: v + dy
    return (f'<path d="M -28 {y(-202)} L 28 {y(-202)} L 0 {y(-168)} Z" fill="{LENCO}" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>'
            f'<circle cx="0" cy="{y(-198)}" r="7" fill="{LENCO}" stroke="{AZ}" stroke-width="3.4"/>')


def tronco(dy=0.0, sw=0.0):
    """gibão cáqui com botões, dois bornais bordados cruzados em X e cinto de couro."""
    y = lambda v: v + dy
    s = (f'<path d="M -40 {y(-190)} Q -40 {y(-206)} -22 {y(-206)} L 22 {y(-206)} Q 40 {y(-206)} 40 {y(-190)} '
         f'L 36 {y(-112)} L -36 {y(-112)} Z" fill="{CAQUI}" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>')
    for yy in (-176, -158, -140):
        s += f'<circle cx="0" cy="{y(yy)}" r="3.2" fill="{COURO2}"/>'
    # alças dos bornais em X (bordadas)
    for d in (-1, 1):
        s += (f'<path d="M {-30 * d} {y(-204)} L {34 * d} {y(-118)}" stroke="{AZ}" stroke-width="12" stroke-linecap="round"/>'
              f'<path d="M {-30 * d} {y(-204)} L {34 * d} {y(-118)}" stroke="{LENCO}" stroke-width="6.5" stroke-linecap="round"/>'
              f'<path d="M {-30 * d} {y(-204)} L {34 * d} {y(-118)}" stroke="#FFE14A" stroke-width="2.4" stroke-dasharray="3 5"/>')
    # cinto
    s += (f'<path d="M -37 {y(-122)} L 37 {y(-122)} L 36 {y(-110)} L -36 {y(-110)} Z" fill="{COURO2}" stroke="{AZ}" stroke-width="3.4" stroke-linejoin="round"/>'
          f'<rect x="-8" y="{y(-123):.2f}" width="16" height="14" rx="3" fill="{OURO}" stroke="{AZ}" stroke-width="2.6"/>')
    return s + lenco(dy)


def bornal(x, y, d=1):
    """bolsinha bordada pendurada no quadril."""
    s = (f'<path d="M -15 -14 L 15 -14 L 13 14 Q 0 22 -13 14 Z" fill="#22B35E" stroke="{AZ}" stroke-width="3.4" stroke-linejoin="round"/>'
         f'<path d="M -15 -14 L 15 -14 L 14 -2 Q 0 4 -14 -2 Z" fill="{LENCO}" stroke="{AZ}" stroke-width="3" stroke-linejoin="round"/>')
    s += estrela(0, 8, 6, 2.6, '#FFE14A', 1.6)
    return f'<g transform="translate({x:.2f} {y:.2f}) scale({d} 1)">{s}</g>'


def calca(dy=0.0):
    y = lambda v: v + dy
    return f'<path d="M -36 {y(-112)} L 36 {y(-112)} L 37 {y(-92)} L 4 {y(-92)} L 0 {y(-100)} L -4 {y(-92)} L -37 {y(-92)} Z" fill="{CAQUI2}" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>'


def alpercata_frente(x, d=1):
    s = (f'<path d="M -16 -6 Q -16 4 0 4 L 20 4 Q 25 -4 14 -8 L -12 -8 Z" fill="{COURO2}" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>'
         f'<path d="M -10 -18 Q 2 -24 16 -12" stroke="{COURO}" stroke-width="5" fill="none" stroke-linecap="round"/>')
    return f'<g transform="translate({x} 0) scale({d} 1)">{s}</g>'


def alpercata_lado(x, y, rot):
    s = (f'<path d="M -14 2 Q -14 10 2 10 L 22 10 Q 26 2 22 0 L -12 0 Z" fill="{COURO2}" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>'
         f'<path d="M -6 0 Q 4 -12 14 0" stroke="{COURO}" stroke-width="5" fill="none" stroke-linecap="round"/>')
    return f'<g transform="translate({x:.2f} {y:.2f}) rotate({rot:.2f})">{s}</g>'


def sombra(rx=56):
    return f'<ellipse cx="0" cy="0" rx="{rx}" ry="9" fill="{AZ}" opacity="0.16"/>'


def frente(cara='bravo', suor=0.0):
    s = sombra()
    for d in (-1, 1):
        s += membro([(14 * d, -98), (15 * d, -14)], CAQUI2, 30, 22)
    s += alpercata_frente(-14, -1) + alpercata_frente(14, 1)
    for d in (-1, 1):
        s += membro([(40 * d, -184), (52 * d, -148), (52 * d, -118)], CAQUI, 30, 22) + mao(54 * d, -110)
    s += calca() + tronco() + bornal(-30, -100, -1) + bornal(30, -100, 1)
    return s + cabeca(cara, suor=suor)


def tira_chapeu(p=1.0):
    """o gesto do fim: braço direito sobe e tira o chapéu, cara feliz. p de 0 (chapéu na cabeça) a 1 (no alto)."""
    p = IO(cl(p))
    s = sombra()
    for d in (-1, 1):
        s += membro([(14 * d, -98), (15 * d, -14)], CAQUI2, 30, 22)
    s += alpercata_frente(-14, -1) + alpercata_frente(14, 1)
    s += membro([(-40, -184), (-52, -148), (-52, -118)], CAQUI, 30, 22) + mao(-52, -112)
    s += calca() + tronco() + bornal(-30, -100, -1) + bornal(30, -100, 1)
    s += cabeca('feliz', chapeu_on=False)
    # braço direito: do lado do corpo até o alto, cotovelo dobrado
    sh = (40, -184)
    el = (lerp(52, 84, p), lerp(-148, -220, p))
    hd = (lerp(52, 70, p), lerp(-118, -306, p))
    s += membro([sh, el, hd], CAQUI, 30, 22)
    hx, hy = hd[0] - 4, hd[1] + 48       # chapéu segue a mão (a aba fica presa na mão)
    s += f'<g transform="translate({hx:.2f} {hy + 240 - 40:.2f}) rotate({lerp(0, 16, p):.2f} 0 -300) scale(0.92)">{chapeu()}</g>'
    s += mao(hd[0], hd[1])
    return s


def corre(pas, v, cara='cansado', suor=1.0, torto=-12):
    """correndo (fugindo) com a mesma mecânica do base.boneco; chapéu torto e suor."""
    P = pas.params(v)
    T, Ll, Lp, lift, heel, vel = P['T'], P['Lland'], P['Lpush'], P['lift'], P['heel'], P['vel']
    duty = cl((Ll + Lp) / (vel * T), 0.18, 0.48)
    ph = pas.fase(v)
    pa, pb = ph % 1, (ph + 0.5) % 1
    bob = 4 * math.cos(2 * math.pi * 2 * (pa - duty / 2)) * cl(P['k'] * 3)
    hy = Bs.HIP_Y + bob
    legs = []
    for p_, hx in ((pb, -9), (pa, 10)):
        x, y, rot = Bs._pe(p_, Ll, Lp, duty, lift, heel)
        kn, ank = Bs._ik(hx, hy, x + hx * 0.3, -9 - y)
        legs.append((p_, hx, kn, ank, rot))
    s = f'<ellipse cx="6" cy="2" rx="58" ry="8" fill="{AZ}" opacity="0.14"/>'
    for i, (p_, hx, kn, ank, rot) in enumerate(legs):
        s += membro([(hx, hy), kn, ank], CAQUI2 if i == 0 else CAQUI, 26, 18)
        s += alpercata_lado(ank[0] + 6, ank[1] - 1, rot)
    fa_ = cl((legs[1][3][0] + Lp) / (Ll + Lp + 1e-6))
    fb_ = cl((legs[0][3][0] + Lp) / (Ll + Lp + 1e-6))

    def braco(lado, up, cor, mcor):
        el = (lerp(60, 58, up) * lado, lerp(-150, -160, up) + bob)
        hd = (lerp(50, 82, up) * lado, lerp(-122, -186, up) + bob)
        sh = (36 * lado, -180 + bob)
        return membro([sh, el, hd], cor, 27, 19) + mao(hd[0], hd[1], mcor)
    corpo = braco(-1, IO(fa_), CAQUI2, PELE2)
    corpo += calca(bob) + tronco(bob) + bornal(-38, -104 + bob, -1) + bornal(38, -104 + bob, 1)
    corpo += braco(1, IO(fb_), CAQUI, PELE)
    cab = cabeca(cara, chapeu_on=False, suor=suor)
    cab += f'<path d="M -46 -252 Q -40 -196 0 -192 Q 40 -196 46 -252" fill="none" stroke="{COURO2}" stroke-width="3" stroke-linecap="round" opacity="0.9"/>'
    cab += f'<g transform="rotate({torto} 0 -262) translate(0 -12) scale(0.92) translate(0 {-260*0.08/0.92:.2f})">{chapeu()}</g>'
    corpo += f'<g transform="translate(0 {bob * 1.15:.2f}) rotate({2.5 * math.sin(2 * math.pi * 2 * pa):.2f} 0 -200)">{cab}</g>'
    s += f'<g transform="rotate(6 0 {hy:.2f}) translate(0 {Bs.DY_CORPO})">{corpo}</g>'
    return s
