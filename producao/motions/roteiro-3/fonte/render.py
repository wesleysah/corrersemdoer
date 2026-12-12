"""Motion roteiro 3: O ar acaba em 2 minutos? Laranja e azul.
Cada quadro é função pura do tempo t. Tempos em v = tempo do arquivo da narração (um áudio só, já com CTA)."""
import sys, math, json, random
sys.path.insert(0, '/home/user/r3/tools')
from lib import *
import base as Bs
Bs.ETIQUETA = False  # sem etiqueta de tênis novo neste vídeo
from base import (card, tag, painel, whip, linha_txt, Passada, corredor, chao_corre, balao_fala,
                  cronometro, CX, CY, CW, CH, PX, PY, PW, PH, WIPE_C)
import pecas as P
import lib as _L, re as _re
_L.ART['tec_fala_sb'] = _re.sub(r'<g transform="rotate\(4 225\.0 75\.0\)">.*?</g>(?=</svg>)', '', _L.ART['tec_fala'])

OFF = 0.25
VOZ_DUR = 45.68
M = json.load(open('/home/user/r3/aud/marcas.json'))

FECHO = M['você'] - 0.3
DUR = OFF + VOZ_DUR + 1.9
CENAS = [('s1', -1.0, M['Primeiro'] - 0.25, 'A'), ('s2', M['Primeiro'] - 0.25, M['Segundo'] - 0.25, 'L'),
         ('s3', M['Segundo'] - 0.25, M['Terceiro'] - 0.25, 'A'), ('s4', M['Terceiro'] - 0.25, M['treino'] - 0.25, 'L'),
         ('s5', M['treino'] - 0.25, FECHO, 'A'), ('fecho', FECHO, 999, 'L')]
BTN, BTN_TXT = '#26150D', AMARELO_C
BTN_Y = 476
AZUL_VIVO = '#2F6BEA'
TRACO = '#603B2A'  # traço e texto dos cartões na paleta café e amarelo


def k(t):
    return t - OFF


def blend(a, b, f):
    return {kk: lerp(a[kk], b[kk], f) for kk in a}


CORRE = dict(k=1, T=0.62, Lland=28, Lpush=40, lift=34, heel=8, vel=300)
ANDA = dict(k=1, T=0.92, Lland=16, Lpush=22, lift=7, heel=4, vel=90)
SPRINT = dict(k=1, T=0.34, Lland=36, Lpush=52, lift=58, heel=8, vel=420)
LEVE = dict(k=1, T=0.70, Lland=22, Lpush=30, lift=22, heel=6, vel=200)


def onibus(x, y, sc=1.0):
    """ônibus simples, de lado, indo para a direita."""
    s = rrect(-80, -62, 160, 58, 14, AMARELO_C, NOITE, 3, (5, 6))
    for i in range(4):
        s += f'<rect x="{-66 + i * 30}" y="-52" width="22" height="20" rx="4" fill="#BFE3F6" stroke="{NOITE}" stroke-width="2.4"/>'
    s += f'<rect x="58" y="-52" width="14" height="30" rx="4" fill="#BFE3F6" stroke="{NOITE}" stroke-width="2.4"/>'
    s += f'<path d="M -80 -24 L 80 -24" stroke="{LARANJA}" stroke-width="5"/>'
    for wx in (-48, 46):
        s += f'<circle cx="{wx}" cy="-4" r="13" fill="{NOITE}"/><circle cx="{wx}" cy="-4" r="5" fill="{CREME}"/>'
    s += f'<rect x="76" y="-18" width="6" height="8" rx="2" fill="{LARANJA_V}" stroke="{NOITE}" stroke-width="2"/>'
    return f'<g transform="translate({x:.2f} {y:.2f}) scale({sc})">{s}</g>'


def fumaca(x, y, v, p):
    """fumacinha do escapamento."""
    if p <= 0: return ''
    s = ''
    for i in range(3):
        q = (v * 1.8 + i / 3) % 1
        s += f'<circle cx="{x - 30 * q:.2f}" cy="{y - 8 * q:.2f}" r="{4 + 7 * q:.2f}" fill="{CREME}" opacity="{0.5 * (1 - q) * p:.3f}"/>'
    return s


def linhas_vel(x, y, p, n=3, col=CREME, op=0.6):
    if p <= 0: return ''
    s = ''
    for i in range(n):
        L = (26 + 10 * (i % 2)) * E(p)
        yy = y + i * 16
        xo = x - 8 * i
        s += f'<path d="M {xo - L:.2f} {yy:.2f} L {xo:.2f} {yy:.2f}" stroke="{col}" stroke-width="3" stroke-linecap="round" opacity="{op:.3f}"/>'
    return s


# ------------------------------------------------------------------ cena 1: sai feito quem perdeu o ônibus e em 2 minutos o ar acaba
PARA1 = M['ar'] + 0.05          # para de vez
SC1 = 0.50
X1, G1 = 136, 478


def _p1(v):
    f = 1 - IO(seg(v, PARA1 - 0.55, 0.5))
    return dict(SPRINT, k=f)


P1 = Passada(-1.5, 10.0, _p1)


def cena1(t, v):
    s = ''
    s += title(180, 92, [[('O', CREME), ('ar', CREME), ('acaba', CREME)], [('em', CREME), ('2', AMARELO_C), ('minutos?', AMARELO_C)]],
               32, v, -0.2, 0.11)
    # chão andando enquanto ele corre
    s += chao_corre(40, 320, G1, P1.dist(v) * SC1, 1.0, CREME)
    # ônibus indo embora
    pb = seg(v, M['feito'] - 0.35, 0.35)
    if pb > 0:
        bx = 258 + 260 * IO(seg(v, M['perdeu'] - 0.1, 1.5))
        if bx < 460:
            s += fumaca(bx - 78, G1 - 18, v, cl(pb))
            s += grp(onibus(bx, G1, 0.78), 0, 14 * (1 - E(pb)), op=cl(pb * 2))
    # cronômetro: dois minutos
    pc = seg(v, M['dois'] - 0.9, 0.4)
    if pc > 0:
        prog = cl((v - (M['dois'] - 0.6)) / 0.9)
        seg_ = int(120 * prog)
        lab = f'{seg_ // 60}:{seg_ % 60:02d}'
        shake = 2.5 * math.sin(v * 40) * seg(v, M['dois'] + 0.3, 0.1) * (1 - seg(v, M['minutos'] + 0.5, 0.3))
        s += grp(cronometro(0, 0, 34, prog, lab), 270, 238, B(pc), rot=shake)
    # personagem: correndo, depois parado ofegante
    if v < PARA1:
        lv = 1 - seg(v, PARA1 - 0.6, 0.4)
        s += linhas_vel(X1 - 48, G1 - 108, lv)
        cara = 'cansado' if v > M['dois'] else 'feliz'
        s += corredor(P1, v, X1, G1, SC1, gordo=True, cara=cara, suor=seg(v, M['dois'], 0.4))
    else:
        pq = seg(v, PARA1, 0.35)
        cur = E(pq)
        sq = 1 + 0.06 * math.sin(pq * math.pi)
        s += f'<g transform="translate({X1} {G1}) scale({SC1 * sq:.4f} {SC1 / sq:.4f})">{P.parado(v, "cansado", True, cur, 0.0, 1.0, outra="joelho")}</g>'
        # baforadas e gotas
        mx, my = X1 + SC1 * 62, G1 + SC1 * (-202)
        for i in range(6):
            t0 = PARA1 + 0.15 + i * 0.75
            s += P.ar(mx, my, seg(v, t0, 0.7), 1.1)
        gy = (v - PARA1) % 0.9 / 0.9
        s += P.gota(X1 - SC1 * 60, G1 + SC1 * (-262) + 22 * gy, 1.3, 1 - gy)
        # 'ufff'
        pu = seg(v, M['sighs'] - 0.2, 0.35)
        pq2 = seg(v, M['Quase'] - 0.3, 0.3)
        if pu > 0 and pq2 < 1:
            wob = 1 + 0.05 * math.sin((v - M['sighs']) * 9)
            s += tag(240, 318, 'ufff…', pu, BRANCO, 17, AZUL, wob * (1 - E(pq2)))
    # a explicação
    s += words_line(180, 540, [('Quase', CREME), ('sempre', CREME), ('é', CREME), ('ritmo,', AMARELO_C)], 22, 800, -0.045,
                    [seg(v, M['Quase'] - 0.1 + i * 0.12, .3) for i in range(4)])
    s += words_line(180, 570, [('não', CREME), ('falta', CREME), ('de', CREME), ('preparo.', CREME)], 22, 800, -0.045,
                    [seg(v, M['falta'] - 0.25 + i * 0.1, .3) for i in range(4)])
    return s


# ------------------------------------------------------------------ cena 2: comece bem mais devagar
def _p2(v):
    return dict(LEVE)


P2 = Passada(8.0, 17.0, _p2)
SC2 = 0.27


def velocimetro(cx, cy, r, ang, v):
    """ang: 0 = leve (esquerda) ... 1 = forte (direita)."""
    s = ''
    n = 24
    for i in range(n):
        a0 = math.pi + math.pi * i / n
        a1 = math.pi + math.pi * (i + 1) / n
        f = i / (n - 1)
        col = VERDE if f < 0.4 else (AMARELO if f < 0.7 else VERMELHO)
        x0, y0 = cx + r * math.cos(a0), cy + r * math.sin(a0)
        x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
        s += f'<path d="M {x0:.2f} {y0:.2f} A {r} {r} 0 0 1 {x1:.2f} {y1:.2f}" stroke="{col}" stroke-width="13" fill="none"/>'
    s += f'<path d="M {cx - r - 8} {cy} A {r + 8} {r + 8} 0 0 1 {cx + r + 8} {cy}" stroke="{AZUL}" stroke-width="2.4" fill="none"/>'
    a = math.pi + math.pi * (0.06 + 0.88 * ang)
    nx, ny = cx + (r - 14) * math.cos(a), cy + (r - 14) * math.sin(a)
    s += f'<path d="M {cx:.2f} {cy:.2f} L {nx:.2f} {ny:.2f}" stroke="{NOITE}" stroke-width="5" stroke-linecap="round"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="8" fill="{LARANJA}" stroke="{NOITE}" stroke-width="2.6"/>'
    s += text(cx - r + 10, cy + 22, 'leve', 12, 800, AZUL, 'middle', -0.02)
    s += text(cx + r - 10, cy + 22, 'forte', 12, 800, AZUL, 'middle', -0.02)
    return s


def cena2(t, v):
    s = card(CX, CY, CW, CH, 'Comece devagar')
    a = ''
    # ponteiro: começa no forte (o erro) e desce pro leve em 'devagar'
    p_in = seg(v, M['Primeiro'] + 0.1, 0.45)
    desce = IO(seg(v, M['devagar'] - 0.35, 0.9))
    tremo = 0.03 * math.sin(v * 30) * (1 - desce)
    ang = lerp(0.95, 0.10, desce) + tremo + 0.015 * math.sin(v * 3)
    a += grp(velocimetro(0, 0, 56, ang, v), 144, PY + 118, B(p_in), ox=0, oy=0)
    # corredor amarelo, trotando leve
    pr = seg(v, M['devagar'] + 0.2, 0.45)
    xr, gy = 250, PY + 160
    if pr > 0:
        a += f'<path d="M 206 {gy} L {PX + PW - 12} {gy}" stroke="{AZUL}" stroke-width="3" stroke-linecap="round" opacity=".45"/>'
        a += grp(corredor(P2, v, xr, gy, SC2, cara='feliz'), 0, 0, B(pr), ox=xr, oy=gy)
    # respiração subindo aos poucos (pulmão de bolinhas)
    pa = seg(v, M['corpo'] - 0.1, 0.4)
    if pa > 0:
        resp = E(seg(v, M['acelerar'] - 0.3, 1.6))
        for i in range(5):
            on = (i + 0.5) / 5 <= resp
            a += f'<rect x="{214 + i * 15}" y="{PY + 24}" width="11" height="14" rx="3.5" fill="{LARANJA if on else "#F1D9A6"}" stroke="{AZUL}" stroke-width="1.6" opacity="{cl(pa * 2):.3f}"/>'
        a += text(250, PY + 54, 'fôlego', 10.5, 800, AZUL, 'middle', -0.02, op=cl(pa * 2))
    s += painel(PX, PY, PW, PH, a, cid='pn2')
    s += linha_txt(CY + CH - 37, 'Mais devagar do que acha.', v, M['devagar'] - 0.2)
    s += linha_txt(CY + CH - 18, 'O fôlego leva uns minutos.', v, M['corpo'] - 0.1)
    return s


# ------------------------------------------------------------------ cena 3: o teste da conversa
SC3 = 0.30
DIMINUI = M['diminui']


def _p3(v):
    f = IO(seg(v, M['sai2'] - 0.4, 0.6)) * (1 - IO(seg(v, DIMINUI, 0.7)))
    return dict(k=1, T=lerp(0.70, 0.46, f), Lland=lerp(26, 38, f), Lpush=lerp(36, 54, f), lift=lerp(30, 54, f), heel=8,
                vel=lerp(240, 400, f))


P3 = Passada(14.0, 27.5, _p3)


def linhas_balao(x, y, w, n, p):
    s = ''
    for i in range(n):
        ww = w * (1 - 0.25 * (i % 2)) * E(cl(p * n - i))
        if ww > 0:
            s += f'<path d="M {x} {y + i * 9} L {x + ww:.2f} {y + i * 9}" stroke="{AZUL}" stroke-width="4" stroke-linecap="round"/>'
    return s


def cena3(t, v):
    s = card(CX, CY, CW, CH, 'Teste da conversa')
    gy = PY + 166
    a = ''
    a += f'<path d="M 180 {PY + 14} L 180 {PY + PH - 14}" stroke="{AZUL}" stroke-width="2.4" stroke-dasharray="2 7" stroke-linecap="round" opacity=".55"/>'
    # esquerda: sabichão conversando (arte do app)
    pl_ = seg(v, M['Segundo'] + 0.15, 0.45)
    if pl_ > 0:
        a += f'<path d="M {PX + 12} {gy} L 170 {gy}" stroke="{AZUL}" stroke-width="3" stroke-linecap="round" opacity=".45"/>'
        g = art('tec_fala_sb', 0, 0, 100, 110, t)
        a += grp(g, 84, gy - 110 + 2, B(pl_), ox=50, oy=110)
    # direita: cheinho correndo, apertando o ritmo
    pr_ = seg(v, M['Segundo'] + 0.35, 0.45)
    xr = 242
    if pr_ > 0:
        a += chao_corre(190, PX + PW - 12, gy, P3.dist(v) * SC3)
        aperta = M['sai2'] - 0.2 < v < DIMINUI + 0.5
        cara = 'cansado' if aperta else 'feliz'
        a += grp(corredor(P3, v, xr, gy, SC3, gordo=True, cara=cara, suor=seg(v, M['sai2'], 0.4) * (1 - seg(v, DIMINUI + 0.5, 0.4))),
                 0, 0, B(pr_), ox=xr, oy=gy)
    s += painel(PX, PY, PW, PH, a, cid='pn3')
    # balão de fala do sabichão: frase inteira
    pf = seg(v, M['frase'] - 0.25, 0.4)
    if pf > 0:
        inner = linhas_balao(84, PY + 22, 64, 3, seg(v, M['frase'], 0.8))
        s += balao_fala(72, PY + 8, 88, 44, (112, PY + 64), inner, B(pf))
    s += grp(badge(0, 0, True, 14, 3.2), 158, PY + 70, B(seg(v, M['certo'] - 0.15, 0.45)))
    # cheinho: palavra... solta... -> diminui
    pw_ = seg(v, M['palavra'] - 0.15, 0.35)
    ps_ = seg(v, M['solta'] - 0.15, 0.35)
    fl = seg(v, DIMINUI - 0.1, 0.3)
    if pw_ > 0 and fl < 0.5:
        wob = 1 + 0.06 * math.sin((v - M['palavra']) * 11)
        s += tag(214, PY + 24, 'palavra…', pw_, BRANCO, 12, AZUL, wob * (1 - 2 * fl))
        s += tag(266, PY + 58, 'solta…', ps_, BRANCO, 12, AZUL, wob * (1 - 2 * fl))
    if fl >= 0.5:
        pd = (fl - 0.5) * 2
        s += tag(242, PY + 40, 'diminui', min(1, pd + 0.01), AMARELO_C, 14, NOITE)
    s += linha_txt(CY + CH - 37, 'Frase inteira: tá certo.', v, M['certo'] - 0.4)
    s += linha_txt(CY + CH - 18, 'Palavra solta? Diminui.', v, M['palavra'] - 0.1)
    return s


# ------------------------------------------------------------------ cena 4: caminhar não é desistir
SC4 = 0.30
B0 = M['Intercalar'] - 0.1      # cursor começa a andar na barra
B1 = M['rápido'] + 0.4
UNIT = (B1 - B0) / 6            # 2 ciclos: corre 1, caminha 2


def modo4(v):
    """0 caminhando, 1 correndo (suave na troca)."""
    if v < B0: return 0.0
    u = (v - B0) / UNIT
    out = 0.0
    for c in range(2):
        a = c * 3
        out = max(out, seg(u, a - 0.15, 0.3) * (1 - seg(u, a + 0.85, 0.3)))
    return out


def _p4(v):
    return blend(ANDA, CORRE, IO(modo4(v)))


P4 = Passada(24.0, 35.0, _p4)


def cena4(t, v):
    s = card(CX, CY, CW, CH, 'Caminhar faz parte')
    a = ''
    # barra do treino: corre 1 min, caminha 2 min, duas vezes
    bx0, bw, by = PX + 16, PW - 32, PY + 22
    u = bw / 6
    pb = seg(v, M['Terceiro'] + 0.15, 0.5)
    if pb > 0:
        for c in range(2):
            x0 = bx0 + c * 3 * u
            a += f'<rect x="{x0 + 1:.2f}" y="{by}" width="{(u - 2) * E(pb):.2f}" height="18" rx="6" fill="{LARANJA}" stroke="{AZUL}" stroke-width="1.6"/>'
            a += f'<rect x="{x0 + u + 1:.2f}" y="{by}" width="{(2 * u - 2) * E(pb):.2f}" height="18" rx="6" fill="{AZUL_VIVO}" stroke="{AZUL}" stroke-width="1.6"/>'
        # legenda
        a += f'<rect x="{bx0}" y="{by + 30}" width="10" height="10" rx="3" fill="{LARANJA}" opacity="{cl(pb * 2):.3f}"/>'
        a += text(bx0 + 15, by + 39, 'corre 1 min', 10.5, 800, AZUL, 'start', -0.02, op=cl(pb * 2))
        lx = bx0 + 104
        a += f'<rect x="{lx}" y="{by + 30}" width="10" height="10" rx="3" fill="{AZUL_VIVO}" opacity="{cl(pb * 2):.3f}"/>'
        a += text(lx + 15, by + 39, 'caminha 2 min', 10.5, 800, AZUL, 'start', -0.02, op=cl(pb * 2))
        # cursor
        if v > B0 - 0.2:
            cx_ = bx0 + bw * cl((v - B0) / (B1 - B0))
            a += f'<path d="M {cx_:.2f} {by - 5} L {cx_:.2f} {by + 23}" stroke="{NOITE}" stroke-width="3" stroke-linecap="round" opacity="{cl((v - B0 + 0.2) * 4):.3f}"/>'
            a += f'<circle cx="{cx_:.2f}" cy="{by - 6}" r="4" fill="{NOITE}" opacity="{cl((v - B0 + 0.2) * 4):.3f}"/>'
    # corredor amarelo alternando
    gy = PY + 170
    pr = seg(v, M['Terceiro'] + 0.35, 0.45)
    xr = 180
    if pr > 0:
        a += chao_corre(PX + 12, PX + PW - 12, gy, P4.dist(v) * SC4)
        a += grp(corredor(P4, v, xr, gy, SC4, cara='feliz'), 0, 0, B(pr), ox=xr, oy=gy)
        md = modo4(v)
        if v > B0:
            a += linhas_vel(xr - 30, gy - 62, md, 2, AZUL, 0.5)
    s += painel(PX, PY, PW, PH, a, cid='pn4')
    # carimbo 'não é desistir'
    pc = seg(v, M['NÃO'] - 0.1, 0.3)
    po = seg(v, M['Intercalar'] - 0.4, 0.3)
    if pc > 0 and po < 1:
        s += f'<g opacity="{1 - po:.3f}">{P.carimbo(180, PY + 112, "NÃO é desistir", pc, -8, 20, VERDE)}</g>'
    s += linha_txt(CY + CH - 37, 'Corre mais tempo no total.', v, M['tempo'] - 0.3)
    s += linha_txt(CY + CH - 18, 'E o fôlego cresce rápido.', v, M['fôlego'] - 0.3)
    return s


# ------------------------------------------------------------------ cena 5: no treino do app, a voz no ouvido
T_CORRE = M['corre'] - 0.1
T_ANDA = M['caminha'] - 0.1
T_LEVE = M['leve'] - 0.2


def fase5(v):
    if v < T_CORRE: return 'aquece'
    if v < T_ANDA: return 'corre'
    if v < T_LEVE: return 'caminha'
    return 'corre2'


def tela_player(sx, sy, sw_, sh_, v, t, fase):
    M_ = 14
    if fase == 'aquece':
        bgc, fg = AMARELO, AZUL
        nome, desc, ativo, dur, t0, key = 'Aquecimento', 'Caminhada leve.', 0, 300, M['treino'] - 1.5, 'anda'
    elif fase in ('corre', 'corre2'):
        bgc, fg = LARANJA, CREME
        nome, desc, key = 'Corre!', 'Leve: dá pra conversar.', 'corre'
        ativo, dur, t0 = (1, 60, T_CORRE) if fase == 'corre' else (3, 60, T_LEVE)
    else:
        bgc, fg = AZUL_VIVO, CREME
        nome, desc, ativo, dur, t0, key = 'Caminha', 'Recupere o fôlego.', 2, 120, T_ANDA, 'anda'
    s = f'<rect x="{sx}" y="{sy}" width="{sw_}" height="{sh_}" fill="{bgc}"/>'
    s += text(sx + M_, sy + 19, 'Treino 1 da semana 1', 7.6, 700, fg, 'start', -0.01)
    s += text(sx + sw_ - M_, sy + 19, 'Encerrar', 7.6, 700, fg, 'end', -0.01)
    n, g = 7, 3
    segw = (sw_ - 2 * M_ - (n - 1) * g) / n
    for i in range(n):
        op = 1 if i == ativo else 0.35
        s += f'<rect x="{sx + M_ + i * (segw + g):.2f}" y="{sy + 27}" width="{segw:.2f}" height="5" rx="2.5" fill="{fg}" opacity="{op}"/>'
    s += text(sx + M_, sy + 62, nome, 19, 800, fg, 'start', -0.04)
    s += text(sx + M_, sy + 80, desc, 9.5, 600, fg, 'start', -0.01)
    rest = max(0, dur - max(0, v - t0))
    s += text(sx + M_, sy + 132, f'{int(rest // 60)}:{int(rest % 60):02d}', 34, 800, fg, 'start', -0.04)
    s += art(key, sx + sw_ - M_ - 74, sy + 86, 74, 82, t)
    chips = ['Sem batida', '150', '160', '170']
    cx_ = sx + M_
    for j, c in enumerate(chips):
        wch = tw(c, 7, 700, 0) + 12
        on = j == 0
        s += f'<rect x="{cx_:.2f}" y="{sy + sh_ - 34}" width="{wch:.2f}" height="15" rx="7.5" fill="{fg if on else "none"}" stroke="{fg}" stroke-width="1.3" opacity="{1 if on else 0.7}"/>'
        s += text(cx_ + wch / 2, sy + sh_ - 24, c, 7, 700, bgc if on else fg, 'middle', 0)
        cx_ += wch + 5
    return s


def tela5(sx, sy, sw_, sh_, v, t):
    ordem = [('aquece', -99), ('corre', T_CORRE), ('caminha', T_ANDA), ('corre2', T_LEVE)]
    out = ''
    for i, (f, ti) in enumerate(ordem):
        if v < ti: break
        nxt = ordem[i + 1][1] if i + 1 < len(ordem) else 999
        if v > nxt + 0.45: continue
        pw = E(seg(v, ti, 0.4)) if i > 0 else 1
        if pw >= 1:
            out += tela_player(sx, sy, sw_, sh_, v, t, f)
        else:
            cid = f'cw{i}'
            out += f'<clipPath id="{cid}"><rect x="{sx}" y="{sy}" width="{sw_ * pw:.2f}" height="{sh_}"/></clipPath><g clip-path="url(#{cid})">{tela_player(sx, sy, sw_, sh_, v, t, f)}</g>'
    return out


def celular(cx, cy, sc, t, v):
    if sc <= 0.001: return ''
    W_, H_ = 222, 236
    x0, y0 = -W_ / 2, -H_ / 2
    BZ = 4.5
    s = rrect(x0, y0, W_, H_, 28, '#10183A', NOITE, 2, (5, 6))
    sx, sy, sw_, sh_ = x0 + BZ, y0 + BZ, W_ - 2 * BZ, H_ - 2 * BZ
    s += f'<clipPath id="cel"><rect x="{sx}" y="{sy}" width="{sw_}" height="{sh_}" rx="24"/></clipPath>'
    s += f'<g clip-path="url(#cel)">{tela5(sx, sy, sw_, sh_, v, t)}</g>'
    return grp(s, cx, cy, sc)


def ondas(x, y, v, p, lado=1):
    """ondas de som saindo para um lado."""
    if p <= 0: return ''
    s = ''
    for i in range(3):
        q = (v * 1.3 + i / 3) % 1
        r = 10 + 26 * q
        a = 0.9
        x0, y0 = x + lado * r * math.cos(a), y - r * math.sin(a)
        x1, y1 = x + lado * r * math.cos(a), y + r * math.sin(a)
        s += f'<path d="M {x0:.2f} {y0:.2f} A {r:.2f} {r:.2f} 0 0 {1 if lado > 0 else 0} {x1:.2f} {y1:.2f}" stroke="{AMARELO_C}" stroke-width="3.2" fill="none" stroke-linecap="round" opacity="{p * (1 - q):.3f}"/>'
    return s


def icone_voz(cx, cy, sc=1.0):
    s = (f'<path d="M -9 -5 L -3 -5 L 4 -11 L 4 11 L -3 5 L -9 5 Z" fill="{AZUL}" stroke="{AZUL}" stroke-width="2" stroke-linejoin="round"/>'
         f'<path d="M 8 -6 Q 12 0 8 6" stroke="{AZUL}" stroke-width="2.4" fill="none" stroke-linecap="round"/>')
    return f'<g transform="translate({cx:.2f} {cy:.2f}) scale({sc})">{s}</g>'


def fala(cx, cy, label, p, pout):
    """pílula da voz do app: ícone de alto-falante + frase."""
    if p <= 0 or pout >= 1: return ''
    size = 17
    w_ = tw(label, size, 800, -0.02)
    ww = w_ + 34 + 36
    hh = 44
    s = rrect(-ww / 2, -hh / 2, ww, hh, hh / 2, BRANCO, NOITE, 3, (4, 5))
    s += icone_voz(-ww / 2 + 28, 0, 1.0)
    s += text(-ww / 2 + 46, size * 0.36, label, size, 800, AZUL, 'start', -0.02)
    return grp(s, cx, cy + 10 * E(pout), B(p) * (1 - 0.15 * E(pout)), op=1 - pout)


CEL5_Y = 328


def cena5(t, v):
    s = ''
    pcel = seg(v, M['treino'] - 0.1, 0.5)
    s += celular(180, CEL5_Y, B(pcel), t, v)
    # voz no ouvido: ondas saindo do celular
    po = seg(v, M['ouvido'] - 0.2, 0.4)
    s += ondas(180 + 118, CEL5_Y - 70, v, po * 0.9, 1)
    s += ondas(180 - 118, CEL5_Y - 70, v, po * 0.9, -1)
    falas = [('Agora corre', M['corre'] - 0.15, M['caminha'] - 0.35), ('Agora caminha', M['caminha'] - 0.15, M['leve'] - 0.55),
             ('Vai mais leve', M['leve'] - 0.35, FECHO + 5)]
    for lab, a_, b_ in falas:
        s += fala(180, 491, lab, seg(v, a_, 0.4), seg(v, b_, 0.25))
    # antes das falas: 'no seu ouvido'
    pn = seg(v, M['ouvido'] - 0.25, 0.4)
    pno = seg(v, M['corre'] - 0.45, 0.25)
    if pn > 0 and pno < 1:
        s += grp(pill(0, 0, 'no seu ouvido', 16, AMARELO_C, NOITE, 800, 3, (4, 5))[0], 180, 491 + 10 * E(pno), B(pn), op=1 - pno)
    return s


# ------------------------------------------------------------------ fecho: logo, enquete e botão
OPC = [('Tô começando', M['começando']), ('Já corro de boa', M['boa'])]


def opcao(cx, cy, label, p, sel, v, tsel):
    if p <= 0: return ''
    W_, H_ = 236, 46
    fill = '#603B2A' if sel > 0 else BRANCO
    bump = 1 + (0.06 * math.exp(-(v - tsel) * 8) if sel > 0 else 0)
    s = rrect(-W_ / 2, -H_ / 2, W_, H_, 14, fill, NOITE, 3, (4, 5))
    s += f'<circle cx="{-W_ / 2 + 26}" cy="0" r="9" fill="{AMARELO_C if sel > 0 else BRANCO}" stroke="{NOITE}" stroke-width="2.6"/>'
    if sel > 0:
        s += f'<circle cx="{-W_ / 2 + 26}" cy="0" r="3.4" fill="#603B2A"/>'
    s += text(-W_ / 2 + 46, 6.3, label, 17.5, 800, AZUL if sel <= 0 else CREME, 'start', -0.03)
    return grp(s, cx, cy + 12 * (1 - E(p)), B(p) * bump, op=cl(p * 2))


def fecho(t, v):
    s = logo(180, 84, 34, LARANJA, NOITE, t=v, t0=FECHO + 0.05)
    # pergunta
    pq = seg(v, M['você'] - 0.1, 0.4)
    s += grp(text(180, 250, 'E você?', 28, 800, NOITE, 'middle', -0.045), 0, 10 * (1 - E(pq)), op=cl(pq * 1.6))
    for i, (lab, ti) in enumerate(OPC):
        p = seg(v, M['você'] + 0.25 + 0.15 * i, 0.4)
        sel = 1 if (v > ti - 0.1 and (i == 1 or v < OPC[1][1] - 0.1)) else 0
        s += opcao(180, 290 + i * 58, lab, p, sel, v, ti - 0.1)
    # frase final
    s += words_line(180, 432, [('Corre', NOITE), ('no', NOITE), ('seu', NOITE), ('ritmo.', LARANJA)], 24, 800, -0.045,
                    [seg(v, M['Corre'] - 0.1 + i * 0.14, .3) for i in range(4)])
    # botão pequeno (o anúncio já tem o botão da Meta)
    fs = 14
    lw = tw('Começar hoje', fs, 800, -0.02)
    aw = 11
    bw_ = lw + 7 + aw + 36
    bh_ = 34
    bt = rrect(-bw_ / 2, -bh_ / 2, bw_, bh_, bh_ / 2, BTN, NOITE, 2.5, (3, 4))
    x0 = -bw_ / 2 + 18
    bt += text(x0, 5.0, 'Começar hoje', fs, 800, BTN_TXT, 'start', -0.02)
    ax_ = x0 + lw + 7
    bt += (f'<path d="M {ax_:.2f} 0 L {ax_ + aw:.2f} 0 M {ax_ + aw - 4:.2f} -4 L {ax_ + aw:.2f} 0 L {ax_ + aw - 4:.2f} 4" '
           f'fill="none" stroke="{BTN_TXT}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>')
    tb = M['Começa'] - 0.15
    pb = seg(v, tb, 0.5)
    pulse = 1 + 0.035 * max(0, math.sin((v - tb - 0.6) * 4.2)) if v > tb + 0.6 else 1
    s += grp(bt, 180, BTN_Y, B(pb) * pulse)
    return s


FUN = {'s1': cena1, 's2': cena2, 's3': cena3, 's4': cena4, 's5': cena5, 'fecho': fecho}


DY = {'s1': -14.0, 's2': 12.5, 's3': 12.5, 's4': 12.5, 's5': 12.5, 'fecho': 30.3}  # centralização vertical por cena
TROCA = {'#2547B5': TRACO, '#34479A': TRACO, '#34477F': TRACO, '#3B5296': TRACO, '#14296F': NOITE}


def mini(op=1.0, dy=0.0, kind='A'):
    if op <= 0: return ''
    ca, cb = (NOITE, LARANJA) if kind == 'L' else (CREME, AMARELO_C)
    return f'<g opacity="{op:.3f}">{logo(180, 96 + DY["s2"] + dy, 23, cb, ca, sw=2)}</g>'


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
    svg = ''.join(out)
    for a_, b_ in TROCA.items():
        svg = svg.replace(a_, b_).replace(a_.lower(), b_)
    return svg
