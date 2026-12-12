"""adereços do cheinho: fones com notinhas e etiqueta de tênis novo."""
import math
from lib import text, AMARELO_C

AZ_, FONE, FONE_C = '#2547B5', '#2F6BEA', '#FFE14A'


def _cl(x, a=0.0, b=1.0): return a if x < a else b if x > b else x


def fones(r):
    """fone de ouvido para cabeça de raio r centrada em (0,0)."""
    bw = 0.22 * r
    band = f'M {-1.02 * r:.2f} {-0.12 * r:.2f} C {-1.12 * r:.2f} {-1.52 * r:.2f} {1.12 * r:.2f} {-1.52 * r:.2f} {1.02 * r:.2f} {-0.12 * r:.2f}'
    s = (f'<path d="{band}" stroke="{AZ_}" stroke-width="{bw + 8:.2f}" fill="none" stroke-linecap="round"/>'
         f'<path d="{band}" stroke="{FONE}" stroke-width="{bw:.2f}" fill="none" stroke-linecap="round"/>')
    cw, ch = 0.36 * r, 0.66 * r
    for d in (-1, 1):
        x = d * 1.0 * r - cw / 2
        s += (f'<rect x="{x:.2f}" y="{-0.40 * r:.2f}" width="{cw:.2f}" height="{ch:.2f}" rx="{0.16 * r:.2f}" fill="{FONE}" stroke="{AZ_}" stroke-width="4"/>'
              f'<circle cx="{d * (1.0 * r + 0.02 * r):.2f}" cy="{-0.07 * r:.2f}" r="{0.09 * r:.2f}" fill="{FONE_C}" stroke="{AZ_}" stroke-width="2.4"/>')
    return s


def _nota_formas(H, kind):
    """formas de uma nota (H = altura da haste). kind 0: colcheia, 1: duas colcheias."""
    def cabeca(x):
        return f'<ellipse cx="{x:.2f}" cy="0" rx="{0.34 * H:.2f}" ry="{0.25 * H:.2f}" transform="rotate(-22 {x:.2f} 0)"/>'
    def haste(x):
        return f'<rect x="{x + 0.22 * H:.2f}" y="{-H:.2f}" width="{0.11 * H:.2f}" height="{H:.2f}"/>'
    if kind == 0:
        sx = 0.22 * H
        flag = (f'<path d="M {sx:.2f} {-H:.2f} Q {sx + 0.62 * H:.2f} {-0.82 * H:.2f} {sx + 0.46 * H:.2f} {-0.38 * H:.2f} '
                f'Q {sx + 0.40 * H:.2f} {-0.64 * H:.2f} {sx + 0.08 * H:.2f} {-0.66 * H:.2f} Z"/>')
        return cabeca(0) + haste(0) + flag
    dx = 0.78 * H
    beam = (f'<path d="M {0.22 * H:.2f} {-H:.2f} L {dx + 0.33 * H:.2f} {-H - 0.14 * H:.2f} '
            f'L {dx + 0.33 * H:.2f} {-H + 0.08 * H:.2f} L {0.22 * H:.2f} {-H + 0.22 * H:.2f} Z"/>')
    return cabeca(0) + haste(0) + cabeca(dx) + f'<rect x="{dx + 0.22 * H:.2f}" y="{-H - 0.1 * H:.2f}" width="{0.11 * H:.2f}" height="{1.1 * H:.2f}"/>' + beam


def nota(H, kind, op=1.0, fill=AMARELO_C):
    f = _nota_formas(H, kind)
    return (f'<g opacity="{op:.3f}"><g fill="{AZ_}" stroke="{AZ_}" stroke-width="{0.16 * H:.2f}" stroke-linejoin="round">{f}</g>'
            f'<g fill="{fill}">{f}</g></g>')


def notinhas(r, v, per=0.85, vida=1.9, H=None, lados=(-1, 1), sobe=1.5):
    """notinhas saindo dos fones e subindo (coordenadas da cabeça, raio r)."""
    H = H or 0.62 * r
    s = ''
    n0 = int(math.floor((v - vida) / per))
    for n in range(n0, n0 + int(vida / per) + 3):
        t0 = n * per
        a = (v - t0) / vida
        if a < 0 or a > 1: continue
        d = lados[n % len(lados)]
        kind = (n // 2) % 2
        op = _cl(a / 0.12) * _cl((1 - a) / 0.35)
        x = d * (1.25 * r + 0.55 * r * a) + 0.12 * r * math.sin(a * 7 + n)
        y = -0.05 * r - sobe * r * a
        sc = 0.7 + 0.3 * _cl(a / 0.25)
        rot = d * 12 * math.sin(a * 5 + n)
        s += f'<g transform="translate({x:.2f} {y:.2f}) rotate({rot:.2f}) scale({sc:.3f})">{nota(H, kind, op)}</g>'
    return s


def etiqueta(ang, d=1, W=84, H=44, label='R$ 899', fs=21):
    """etiqueta de preço amarrada em (0,0); corpo na direção d (1 direita, -1 esquerda), girada ang graus."""
    L = 16
    k = 0.5 * H
    pts = [(L, 0), (L + 14, -k), (L + 14 + W, -k), (L + 14 + W, k), (L + 14, k)]
    d_ = 'M ' + ' L '.join(f'{d * x:.2f} {y:.2f}' for x, y in pts) + ' Z'
    cx = d * (L + 14 + W / 2 + 4)
    s = (f'<path d="M 0 0 Q {d * L * 0.5:.2f} 5 {d * (L + 8):.2f} 0" stroke="{AZ_}" stroke-width="3" fill="none" stroke-linecap="round"/>'
         f'<path d="{d_}" fill="{FONE_C}" stroke="{AZ_}" stroke-width="4" stroke-linejoin="round"/>'
         f'<circle cx="{d * (L + 10):.2f}" cy="0" r="4.2" fill="{AZ_}"/>'
         + text(cx, fs * 0.36, label, fs, 800, AZ_, 'middle', -0.03))
    return f'<g transform="rotate({ang:.2f})">{s}</g>'
