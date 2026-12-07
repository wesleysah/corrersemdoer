import sys, os, math, json, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/home/claude/sb')
import tela2
from tela2 import geometria, barra

W, H, FPS = 1080, 1920, 30
SB = '/home/claude/sb/'; TL = '/home/claude/anim/tel/'
OUT = '/home/claude/anim/out/'; os.makedirs(OUT, exist_ok=True)
BOX = json.load(open(SB + 'boxes.json'))

def hexc(c): return np.array(c[:3], np.float32)
LA = (226, 74, 21); AZ = (47, 107, 234); AZE = (37, 71, 181); VDE = (28, 120, 72); CRM = (251, 248, 240); AMA = (255, 225, 74)

# ---------- easing ----------
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def eout(p): p = clamp(p); return 1 - (1 - p) ** 4            # freio longo (ramp)
def eexpo(p): p = clamp(p); return 1 if p >= 1 else 1 - 2 ** (-10 * p)
def einout(p): p = clamp(p); return p * p * (3 - 2 * p)
def eback(p, s=1.6): p = clamp(p) - 1; return 1 + p * p * ((s + 1) * p + s)

# ---------- celular: camadas em cache ----------
_cam = {}
def camadas(foto):
    if foto in _cam: return _cam[foto]
    a, q, m, tmask = geometria(foto)
    out = a.astype(np.float32)
    band = cv2.dilate(tmask, np.ones((9, 9), np.uint8)) > 0
    gg = out[..., 1]; mx = np.maximum(out[..., 0], out[..., 2])
    out[..., 1] = np.where(band & (gg > mx), mx, gg)
    h, w = tmask.shape; yy, xx = np.mgrid[0:h, 0:w]
    ys, xs = np.nonzero(tmask); cx, cy = xs.mean(), ys.mean()
    v = ((xx - cx) * 0.55 + (yy - cy) * -0.83) / max(h, w)
    gl = (np.clip((v + 0.05) * 3.2, 0, 1) * 0.06).astype(np.float32)[..., None]
    inner = (cv2.GaussianBlur(cv2.erode(tmask * 255, np.ones((5, 5), np.uint8), 2), (0, 0), 3) / 255.0).astype(np.float32)[..., None]
    al = (m / 255.0).astype(np.float32)[..., None]
    alpha = np.maximum(out[..., 3], m).astype(np.float32)
    _cam[foto] = dict(base=out[..., :3], q=q, gl=gl, inner=inner, al=al, alpha=alpha, size=(w, h))
    return _cam[foto]

def homog(foto):
    c = camadas(foto)
    return cv2.getPerspectiveTransform(np.float32([[0, 0], [1179, 0], [1179, 2556], [0, 2556]]), c['q'])

_tel = {}
def tela_img(nome):
    if nome not in _tel:
        _tel[nome] = np.array(barra(Image.open(nome).convert('RGB')))
    return _tel[nome]

NAVH = 310
def tela_scroll(full, off, nav=True):
    if full not in _tel: _tel[full] = np.array(Image.open(full).convert('RGB'))
    F = _tel[full]; off = int(clamp(off, 0, F.shape[0] - 2556))
    win = F[off:off + 2556].copy()
    if nav: win[-NAVH:] = F[-NAVH:]
    if off > 0:   # área segura do topo (status bar) com o fundo do app
        topo = 150; g = np.linspace(1, 0, 40)[:, None, None]
        win[:topo] = F[0:1, 5:6]
        win[topo:topo + 40] = (F[0:1, 5:6] * g + win[topo:topo + 40] * (1 - g)).astype(np.uint8)
    return np.array(barra(Image.fromarray(win)))

_ph = {}
def celular(foto, scr, key=None):
    """devolve RGBA float (photo size) com a tela encaixada"""
    if key and (foto, key) in _ph: return _ph[(foto, key)]
    c = camadas(foto); w, h = c['size']
    Mh = homog(foto)
    warp = cv2.warpPerspective(scr, Mh, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    warp = warp * 0.97 + 3
    warp = warp + (255 - warp) * c['gl']
    warp = warp * (0.86 + 0.14 * c['inner'])
    rgb = c['base'] * (1 - c['al']) + warp * c['al']
    res = np.dstack([rgb, c['alpha']])
    if key:
        if len(_ph) > 40: _ph.clear()
        _ph[(foto, key)] = res
    return res

# ---------- transformação do celular no quadro ----------
BASE_H = 0.72 * H
def pose_matrix(foto, cx, cy, s, rz, ry):
    """homografia: imagem da foto -> quadro. ry = giro em Y (graus), rz = giro no plano"""
    w, h = camadas(foto)['size']
    k = BASE_H / h * s
    pts = np.float32([[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]]) * k
    a = math.radians(ry); f = 2600.0
    out = []
    for x, y in pts:
        X = x * math.cos(a); Z = x * math.sin(a)
        d = f / (f + Z)
        out.append([X * d, y * d])
    out = np.float32(out)
    t = math.radians(rz); R = np.float32([[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]])
    out = out @ R.T + np.float32([cx, cy])
    return cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), out)

def fundo(cor, cor2=None, wipe=0.0, lado=1):
    """fundo sólido com leve luz radial; wipe = faixa da cor nova entrando pelo lado"""
    bg = np.empty((H, W, 3), np.float32); bg[:] = hexc(cor)
    if cor2 is not None and wipe > 0:
        x = int(W * eout(wipe) * 1.0)
        if lado > 0: bg[:, W - x:] = hexc(cor2)
        else: bg[:, :x] = hexc(cor2)
    return bg

_rad = None
def luz(bg):
    global _rad
    if _rad is None:
        yy, xx = np.mgrid[0:H, 0:W]
        d = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * 0.45) / H) ** 2)
        _rad = (1.07 - 0.22 * np.clip(d * 1.6, 0, 1)).astype(np.float32)[..., None]
    return np.clip(bg * _rad, 0, 255)

def desenha_cel(bg, ph, Mf, sombra=True, alpha_mult=1.0):
    al = cv2.warpPerspective(ph[..., 3], Mf, (W, H), flags=cv2.INTER_LINEAR) / 255.0 * alpha_mult
    if sombra:
        sm = cv2.resize(al, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        sm = cv2.GaussianBlur(sm, (0, 0), 9)
        sm = np.roll(np.roll(sm, 9, 0), 5, 1)
        sm = cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
        bg = bg * (1 - 0.42 * sm) + np.float32([10, 20, 60]) * 0.42 * sm
    rgb = cv2.warpPerspective(ph[..., :3], Mf, (W, H), flags=cv2.INTER_LINEAR)
    a = al[..., None]
    return bg * (1 - a) + rgb * a

# ---------- extras ----------
LOGO = Image.open(SB + 'logo_oficial.png').convert('RGBA')
def cola_rgba(fr, im, x, y, op=1.0):
    im = np.array(im).astype(np.float32); h, w = im.shape[:2]
    x0, y0 = int(x), int(y); x1, y1 = max(x0, 0), max(y0, 0); x2, y2 = min(x0 + w, W), min(y0 + h, H)
    if x2 <= x1 or y2 <= y1: return fr
    sub = im[y1 - y0:y2 - y0, x1 - x0:x2 - x0]; a = sub[..., 3:4] / 255 * op
    fr[y1:y2, x1:x2] = fr[y1:y2, x1:x2] * (1 - a) + sub[..., :3] * a
    return fr

def logo(fr, t0, t, larg=300, y=110, balanco=True):
    p = t - t0
    if p < 0: return fr
    s = eback(p / 0.45, 2.2) if p < 0.45 else 1.0
    lw = max(2, int(larg * s)); lg = LOGO.resize((lw, int(LOGO.height * lw / LOGO.width)), Image.LANCZOS)
    if balanco: lg = lg.rotate(1.5 * math.sin(p * 2.2), resample=Image.BICUBIC, expand=True)
    return cola_rgba(fr, lg, W / 2 - lg.width / 2, y + (larg * 0.72 - lg.height) / 2 + 40 - 40, op=clamp(p / 0.15))

def toque(fr, x, y, p):
    """círculo de toque (ref. Equ)"""
    if not 0 <= p <= 1: return fr
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    r = 20 + 70 * eout(p); a = int(200 * (1 - p))
    d.ellipse((x - 36, y - 36, x + 36, y + 36), fill=(37, 71, 181, int(110 * (1 - eout(p * 1.3)))))
    d.ellipse((x - r, y - r, x + r, y + r), outline=(37, 71, 181, a), width=9)
    return cola_rgba(fr, ov, 0, 0)

def ponto(foto, Mf, sx, sy):
    """ponto da tela (px do print 1179x2556) -> quadro"""
    M = Mf @ homog(foto); v = M @ np.array([sx, sy, 1.0]); return v[0] / v[2], v[1] / v[2]
