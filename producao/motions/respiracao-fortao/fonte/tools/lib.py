"""Primitivas de desenho (SVG) no padrão Correr Sem Doer. Coordenadas em CSS px 360x640 (render x3)."""
import math, json, re, sys
sys.path.insert(0, '/home/user/resp/tools')
from PIL import ImageFont
import smil

W, H = 360, 640
AZUL, CREME, LARANJA, AMARELO, AMARELO_C, VERDE = '#2547B5', '#FBF8F0', '#E24A15', '#F6DD2B', '#FFE14A', '#22B35E'
import os
PALETAS = {
  'ceu_laranja': ('#14296F', ('#9CD4F3', '#8CCBEF', '#79BCE4'), ('#F0602A', '#E24A15', '#C93D0E')),
  'padrao':   ('#14296F', ('#2C52C4', '#2547B5', '#1E3C9E'), ('#F0602A', '#E24A15', '#C93D0E')),
  'verde':    ('#0B3B29', ('#1A774C', '#156A44', '#0F5535'), ('#136F78', '#0E5E66', '#094A51')),
  'grafite':  ('#15161B', ('#3A3C46', '#31333C', '#24262D'), ('#2C3A47', '#25323E', '#1B252E')),
  'turquesa': ('#04393B', ('#0D7476', '#0B686A', '#075557'), ('#0A5E66', '#084F57', '#063E44')),
  'cafe':     ('#26150D', ('#6E4532', '#603B2A', '#4C2E20'), ('#3E2C25', '#35251F', '#281C17')),
}
PAL = os.environ.get('PAL', 'ceu_laranja')
NOITE, LARANJA_V, VERMELHO, BRANCO, PELE = PALETAS[PAL][0], '#FF6B2C', '#EE3B2E', '#FFFDF8', '#F2BE96'
BOX_AM, BOX_RS = '#FFF3C4', '#FFE3D6'

ART = json.load(open('/home/user/ART.json'))
_fonts = {}


def font(w, s):
    k = (w, round(s * 10))
    if k not in _fonts:
        f = ImageFont.truetype('/home/user/fonts/sora-var.ttf', 1000)
        f.set_variation_by_axes([w])
        _fonts[k] = f
    return _fonts[k]


def tw(txt, size, w=800, ls=0.0):
    """largura do texto em px (com kerning), letter-spacing em em."""
    f = font(w, size)
    return f.getlength(txt) * size / 1000 + ls * size * max(len(txt) - 1, 0)


# ---------- tempo ----------
def cl(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def seg(t, a, d):
    return cl((t - a) / d) if d > 0 else (1.0 if t >= a else 0.0)


def E(p):  # easeOutCubic
    p = cl(p); return 1 - (1 - p) ** 3


def IO(p):
    p = cl(p); return 4 * p ** 3 if p < .5 else 1 - (-2 * p + 2) ** 3 / 2


def B(p, c1=2.0):  # back (overshoot)
    p = cl(p); c3 = c1 + 1
    return 1 + c3 * (p - 1) ** 3 + c1 * (p - 1) ** 2


def spring(p, f=2.2, z=5.0):
    """mola amortecida 0->1 com overshoot."""
    if p <= 0: return 0.0
    return 1 - math.exp(-z * p) * math.cos(2 * math.pi * f * p)


def lerp(a, b, p):
    return a + (b - a) * p


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


# ---------- texto ----------
def text(x, y, s, size, w=800, fill=CREME, anchor='middle', ls=-0.04, op=1.0, extra=''):
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-family="Sora" font-weight="{w}" font-size="{size}" '
            f'letter-spacing="{ls * size:.3f}" fill="{fill}" text-anchor="{anchor}" opacity="{op:.3f}" {extra}>{esc(s)}</text>')


def words_line(cx, base, words, size, w=800, ls=-0.045, prog=None):
    """linha centralizada palavra a palavra. words=[(txt,cor)], prog=[p por palavra] (entrada sobe 10px)."""
    sp = tw(' ', size, w) + ls * size
    ws = [tw(t, size, w, ls) for t, _ in words]
    total = sum(ws) + sp * (len(words) - 1)
    x = cx - total / 2
    out = []
    for i, ((t, c), wd) in enumerate(zip(words, ws)):
        p = 1.0 if prog is None else prog[i]
        if p > 0:
            dy = (1 - E(p)) * 12
            out.append(text(x, base + dy, t, size, w, c, 'start', ls, op=cl(p * 1.6)))
        x += wd + sp
    return ''.join(out)


def title(cx, top, lines, size, t, t0, step=0.09, w=800, lh=1.12, ls=-0.045, hold_from=None):
    """título de várias linhas, palavras entram em sequência a partir de t0."""
    out = []; k = 0
    for li, ln in enumerate(lines):
        base = top + size * 0.80 + li * size * lh
        prog = []
        for _ in ln:
            prog.append(seg(t, t0 + k * step, 0.32)); k += 1
        out.append(words_line(cx, base, ln, size, w, ls, prog))
    return ''.join(out)


# ---------- formas ----------
def rrect(x, y, w, h, r, fill, stroke=NOITE, sw=3, shadow=(6, 7), op=1.0):
    s = ''
    if shadow:
        s += f'<rect x="{x + shadow[0]:.2f}" y="{y + shadow[1]:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r}" fill="{NOITE}"/>'
    s += f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
    return f'<g opacity="{op:.3f}">{s}</g>' if op < 1 else s


def grp(inner, tx=0, ty=0, s=1.0, rot=0, ox=0, oy=0, op=1.0, clip=None):
    """transform em torno de (ox,oy)."""
    if op <= 0.001 or s <= 0.001: return ''
    tr = f'translate({tx + ox:.3f} {ty + oy:.3f}) rotate({rot:.3f}) scale({s:.4f}) translate({-ox:.3f} {-oy:.3f})'
    a = f' opacity="{op:.3f}"' if op < 0.999 else ''
    c = f' clip-path="url(#{clip})"' if clip else ''
    return f'<g transform="{tr}"{a}{c}>{inner}</g>'


def badge(cx, cy, ok, r=16, sw=3):
    fill = VERDE if ok else VERMELHO
    s = f'<circle cx="{cx + 3:.2f}" cy="{cy + 4:.2f}" r="{r}" fill="{NOITE}"/>'
    s += f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r}" fill="{fill}" stroke="{NOITE}" stroke-width="{sw}"/>'
    k = r * 0.42
    if ok:
        s += (f'<path d="M {cx - k:.2f} {cy + 0.05 * r:.2f} L {cx - 0.12 * r:.2f} {cy + k:.2f} L {cx + k:.2f} {cy - k * 0.75:.2f}" '
              f'fill="none" stroke="#fff" stroke-width="{r * 0.24:.2f}" stroke-linecap="round" stroke-linejoin="round"/>')
    else:
        s += (f'<path d="M {cx - k:.2f} {cy - k:.2f} L {cx + k:.2f} {cy + k:.2f} M {cx + k:.2f} {cy - k:.2f} L {cx - k:.2f} {cy + k:.2f}" '
              f'stroke="#fff" stroke-width="{r * 0.24:.2f}" stroke-linecap="round"/>')
    return s


def pill(cx, cy, label, size, fill=BRANCO, color=AZUL, w=800, sw=3, shadow=(4, 5), padx=None, h=None, ls=-0.02):
    tw_ = tw(label, size, w, ls)
    px = padx if padx is not None else size * 0.95
    hh = h if h is not None else size * 2.1
    ww = tw_ + 2 * px
    x, y = cx - ww / 2, cy - hh / 2
    s = rrect(x, y, ww, hh, hh / 2, fill, NOITE, sw, shadow)
    s += text(cx, cy + size * 0.36, label, size, w, color, 'middle', ls)
    return s, ww


# ---------- arte do app ----------
def art(key, x, y, w, h, t, extra=''):
    vb, inner = smil.inner(ART[key], t)
    return (f'<svg x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" viewBox="{vb}" '
            f'preserveAspectRatio="xMidYMax meet" overflow="visible" {extra}>{inner}</svg>')


# ---------- logo ----------
def logo(cx, top, fs, color_b=AMARELO_C, color_a=CREME, t=None, t0=0.0, sw=3):
    """logo oficial: balão 'nem doeu!' + correr / sem doer. t=None => estático."""
    a_fs = fs * 1.527
    l1_top = top + fs * 1.02
    l1_h = a_fs * 0.84
    l2_h = fs * 0.84
    # baseline: linha com line-height .84 -> conteúdo (asc .98 / desc .26 aprox. da Sora) centrado
    asc, desc = 0.97, 0.29
    b1 = l1_top + (l1_h - (asc + desc) * a_fs) / 2 + asc * a_fs
    b2 = l1_top + l1_h + (l2_h - (asc + desc) * fs) / 2 + asc * fs
    ls = -0.065
    pa = pb = pbal = 1.0
    if t is not None:
        pbal = seg(t, t0, 0.45); pa = seg(t, t0 + 0.12, 0.5); pb = seg(t, t0 + 0.24, 0.5)
    out = ''
    if pa > 0:
        out += text(cx, b1 + (1 - E(pa)) * 40 * fs / 58, 'correr', a_fs, 800, color_a, 'middle', ls, op=cl(pa * 1.8))
    if pb > 0:
        out += text(cx, b2 + (1 - E(pb)) * 40 * fs / 58, 'sem doer', fs, 800, color_b, 'middle', ls, op=cl(pb * 1.8))
    # balão
    bf = fs * 0.34
    bw, bh = bf * 7.26, bf * 2.95
    bcx = cx - bf * 0.49
    bcy = top + bh / 2
    tail = (f'<rect x="{-bf * 0.35:.2f}" y="{-bf * 0.35:.2f}" width="{bf * 0.7:.2f}" height="{bf * 0.7:.2f}" fill="{BRANCO}" '
            f'transform="translate({(0.46 * bw - bw / 2):.2f} {bh / 2:.2f}) rotate(45)"/>'
            f'<path d="M {bf * 0.35:.2f} {-bf * 0.35:.2f} L {bf * 0.35:.2f} {bf * 0.35:.2f} L {-bf * 0.35:.2f} {bf * 0.35:.2f}" fill="none" '
            f'stroke="{NOITE}" stroke-width="{sw}" stroke-linejoin="miter" transform="translate({(0.46 * bw - bw / 2):.2f} {bh / 2:.2f}) rotate(45)"/>')
    body = (f'<rect x="{-bw / 2:.2f}" y="{-bh / 2:.2f}" width="{bw:.2f}" height="{bh:.2f}" rx="{bh / 2:.2f}" fill="{BRANCO}" stroke="{NOITE}" stroke-width="{sw}"/>'
            + tail
            + f'<rect x="{-bw / 2 + sw / 2:.2f}" y="{bh / 2 - sw * 1.6:.2f}" width="{bw - sw:.2f}" height="{sw * 1.1:.2f}" fill="{BRANCO}" opacity="0"/>'
            + text(0, bf * 0.36, 'nem doeu!', bf, 800, AZUL, 'middle', -0.03))
    if pbal > 0:
        s = B(pbal)
        out += f'<g transform="translate({bcx:.2f} {bcy:.2f}) rotate(-2.5) scale({s:.4f})">{body}</g>'
    return out


def logo_h(fs):
    return fs * 1.02 + fs * 1.527 * 0.84 + fs * 0.84


# ---------- fundos ----------
DEFS = f'''<defs>
<radialGradient id="gA" cx="50%" cy="45%" r="75%" fx="50%" fy="45%"><stop offset="0" stop-color="{PALETAS[PAL][1][0]}"/><stop offset=".55" stop-color="{PALETAS[PAL][1][1]}"/><stop offset="1" stop-color="{PALETAS[PAL][1][2]}"/></radialGradient>
<radialGradient id="gL" cx="50%" cy="45%" r="75%" fx="50%" fy="45%"><stop offset="0" stop-color="{PALETAS[PAL][2][0]}"/><stop offset=".55" stop-color="{PALETAS[PAL][2][1]}"/><stop offset="1" stop-color="{PALETAS[PAL][2][2]}"/></radialGradient>
<radialGradient id="gY" cx="50%" cy="45%" r="75%" fx="50%" fy="45%"><stop offset="0" stop-color="#FFC94A"/><stop offset=".55" stop-color="#FDB42C"/><stop offset="1" stop-color="#F09A1C"/></radialGradient>
</defs>'''


def bg(kind):
    return f'<rect x="-10" y="-10" width="{W + 20}" height="{H + 20}" fill="url(#{ {"A": "gA", "Y": "gY"}.get(kind, "gL") })"/>'
