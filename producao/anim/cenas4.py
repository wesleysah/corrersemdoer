from anim import *
import glob
MOV = '/home/claude/anim/mov3/'
import os
D1 = float(os.environ.get('CSD_D1', '6.0'))    # fala do modo bolso
D2 = float(os.environ.get('CSD_D2', '13.6'))   # cena da técnica (pisada + passada)
D = D1 + D2
CORTE = float(os.environ.get('CSD_CORTE', '0.9'))  # pausa tirada antes do preço
SORA = '/root/.fonts/sora/'
SX = SORA + 'Sora-ExtraBold.ttf'; SB_ = SORA + 'Sora-Bold.ttf'; SS = SORA + 'Sora-SemiBold.ttf'
AMA2 = (246, 205, 38)

def idle(t, amp=1.0):
    return dict(dy=14 * amp * math.sin(2 * math.pi * t / 3.1),
                ry=6.5 * amp * math.sin(2 * math.pi * t / 4.4 + 0.7),
                rz=1.3 * amp * math.sin(2 * math.pi * t / 5.3 + 1.9),
                s=1 + 0.008 * amp * math.sin(2 * math.pi * t / 1.9))

class C:
    def __init__(self, **k): self.__dict__.update(k)

_mv = {}
def movf(nome, tl):
    fs = _mv.get(nome)
    if fs is None: fs = _mv[nome] = sorted(glob.glob(f'{MOV}{nome}_*.jpg'))
    k = int(clamp(round(tl * FPS), 0, len(fs) - 1))
    img = cv2.cvtColor(cv2.imread(fs[k]), cv2.COLOR_BGR2RGB)
    return np.array(barra(Image.fromarray(img))), None

def tela(nome): return lambda tl: movf(nome, tl)

DARK = (16, 22, 48)
ZOOM = float(os.environ.get('CSD_ZOOM', '0.65')); ZOOM_DY = float(os.environ.get('CSD_ZDY', '440'))
S = [
 C(t0=0.0, t1=6.8, foto=7, bg=LA, ent='ramp', cx=540, cy=1080, s=0.86, scr=tela('c1'), logo=0.25),
 C(t0=6.8, t1=9.7, foto=5, bg=AZE, ent='dive', side=1, scr=tela('c2')),
 C(t0=9.7, t1=13.5, foto=10, bg=LA, ent='whip', side=1, troca=12.85 - 9.7, bg2=AZ, scr=tela('c3')),
 C(t0=13.5, t1=16.1 + D1, foto=7, bg=AMA2, ent='whip', side=-1, push=0.10, troca=2.5, bg2=DARK, scr=tela('n4')),
 C(t0=16.1 + D1, t1=23.6 + D1, foto=10, bg=VDE, ent='whip', side=1, scr=tela('c5')),
 C(t0=23.6 + D1, t1=28.4 + D1, foto=5, bg=AZE, ent='whip', side=-1, push=0.12, taps='c6', scr=tela('c6')),
 C(t0=28.4 + D1, t1=33.5 + D1, foto=7, bg=AZ, ent='whip', side=1, push=0.10, scr=tela('n7')),
 C(t0=33.5 + D1, t1=33.5 + D, foto=10, bg=LA, ent='spin', side=-1, push=0.06, taps='tec2', zoomw=[(1.35, 6.95), (7.75, 13.6)], scr=tela('tec2')),
 C(t0=33.5 + D, t1=36.7 + D, foto=5, bg=AMA2, ent='whip', side=1, push=0.12, scr=tela('c8')),
 C(t0=36.7 + D, t1=40.8 + D, foto=7, bg=AZ, ent='whip', side=-1, story=1.25, scr=tela('c9')),
 C(t0=40.8 + D, t1=49.0 + D, foto=10, bg=LA, ent='rise', side=1, cx=540, cy=1080, s=0.86, pull=True, logo=0.2, scr=tela('c10')),
]
for sc in S: sc.__dict__.setdefault('cx', 540); sc.__dict__.setdefault('cy', 960); sc.__dict__.setdefault('s', 1.0)
TAPS = {}
for f in glob.glob(MOV + 'taps_*.json'): TAPS.update(json.load(open(f)))

def pose(sc, tl):
    dur = sc.t1 - sc.t0
    i = idle(sc.t0 + tl)
    cx, cy, s, ry, rz = sc.cx, sc.cy + i['dy'], sc.s * i['s'], i['ry'], i['rz']
    if getattr(sc, 'push', 0): s *= 1 + sc.push * einout((tl - 0.5) / (dur - 0.8))
    if getattr(sc, 'pull', False): s *= 1.12 - 0.14 * einout(tl / 8.2)
    for a, b in getattr(sc, 'zoomw', []):          # aproxima no vídeo da técnica
        k = einout(clamp((tl - a) / 0.6)) * (1 - einout(clamp((tl - (b - 0.6)) / 0.6)))
        s *= 1 + ZOOM * k; cy += ZOOM_DY * k; ry *= 1 - 0.6 * k; rz *= 1 - 0.6 * k
    e = sc.ent; side = getattr(sc, 'side', 1)
    if e == 'whip':
        p = eexpo(tl / 0.6); cx += side * W * 1.25 * (1 - p); ry += side * 28 * (1 - p); rz += side * 7 * (1 - p)
    elif e == 'ramp':
        p = eout(tl / 1.1); cy += H * 0.9 * (1 - p); s *= 1 + 0.35 * (1 - p); ry += 30 * (1 - p); rz += -10 * (1 - p)
    elif e == 'dive':
        p = eexpo(tl / 0.7); s *= 0.45 + 0.55 * p; ry += 40 * (1 - p)
    elif e == 'spin':
        p = eout(tl / 0.9); ry += -88 * (1 - p); s *= 0.9 + 0.1 * p
    elif e == 'rise':
        p = eout(tl / 0.9); cy += H * 0.8 * (1 - p); rz += 8 * (1 - p)
    return cx, cy, s, rz, ry

def veloc_alta(sc, tl):
    return tl < {'whip': 0.45, 'ramp': 0.7, 'dive': 0.45, 'spin': 0.6, 'rise': 0.6}.get(sc.ent, 0)

def bg_de(i, tl):
    sc = S[i]
    bg = fundo(S[i - 1].bg, sc.bg, tl / 0.45, getattr(sc, 'side', 1)) if (i > 0 and tl < 0.5) else fundo(sc.bg)
    if getattr(sc, 'troca', None) is not None and tl >= sc.troca:
        bg = fundo(sc.bg, sc.bg2, (tl - sc.troca) / 0.4, 1)
    return luz(bg)

STORY = None
def story_img():
    global STORY
    if STORY is None:
        STORY = Image.open(MOV + 'story_pick.png').convert('RGB')
    return STORY

def flash_story(fr, tl, t0, dy=0.0):
    p = tl - t0
    if p < 0: return fr
    im = story_img()
    # cartão sai da tela e ocupa o quadro inteiro
    q = eback(clamp(p / 0.45), 1.3)
    sw = 0.42 + (1.0 - 0.42) * q
    rot = -6 * (1 - clamp(p / 0.45))
    zoom = 1 + 0.03 * clamp((p - 0.45) / 2.5)
    w = int(W * sw * zoom); h = int(H * sw * zoom)
    card = im.resize((max(2, w), max(2, h)), Image.LANCZOS)
    r = int(40 * (1 - clamp(p / 0.45)))
    if r > 0:
        mk = Image.new('L', card.size, 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, card.width - 1, card.height - 1), r, fill=255)
        card.putalpha(mk)
    else: card = card.convert('RGBA')
    card = card.rotate(rot, resample=Image.BICUBIC, expand=True)
    fr = cola_rgba(fr, card, W / 2 - card.width / 2, H / 2 - card.height / 2 + dy)
    fl = clamp(1 - p / 0.35) ** 1.5           # flash de câmera
    if fl > 0: fr = fr * (1 - fl) + 255 * fl
    return fr

def frame_cena(i, tg):
    sc = S[i]; tl = tg - sc.t0
    fr = bg_de(i, tl)
    if i > 0 and tl < 0.25 and sc.ent in ('whip', 'dive', 'spin', 'rise'):
        pv = S[i - 1]; ptl = pv.t1 - pv.t0
        cx, cy, s, rz, ry = pose(pv, ptl)
        q = (tl / 0.25) ** 2; side = getattr(sc, 'side', 1)
        if sc.ent == 'rise': cy -= H * 1.1 * q
        else: cx -= side * W * 1.3 * q; ry -= side * 25 * q
        if getattr(pv, 'story', None) is not None:
            fr = flash_story(fr, ptl, pv.story, -H * 1.15 * q)      # o story sai para cima
        else:
            img, key = pv.scr(ptl - 0.001)
            fr = desenha_cel(fr, celular(pv.foto, img, key), pose_matrix(pv.foto, cx, cy, s, rz, ry))
    cx, cy, s, rz, ry = pose(sc, tl)
    img, key = sc.scr(tl)
    Mf = pose_matrix(sc.foto, cx, cy, s, rz, ry)
    fr = desenha_cel(fr, celular(sc.foto, img, key), Mf)
    if getattr(sc, 'logo', None) is not None: fr = logo(fr, sc.logo, tl, y=95)
    if getattr(sc, 'taps', None):
        for tt, (x, y, w, h) in TAPS.get(sc.taps, []):
            px = x + (w * 0.22 if w > 200 else w / 2); py = y + h / 2
            X, Y = ponto(sc.foto, Mf, px * 3, py * 3)
            fr = toque(fr, X, Y, (tl - tt + 0.12) / 0.6)
    if getattr(sc, 'story', None) is not None: fr = flash_story(fr, tl, sc.story)
    return fr

def frame(tg, i):
    sc = S[i]; tl = tg - sc.t0
    if veloc_alta(sc, tl):
        acc = None; N = 9
        for k in range(N):
            f = frame_cena(i, tg + (k - (N - 1) / 2) / (N * FPS) * 1.4)
            acc = f if acc is None else acc + f
        return acc / N
    return frame_cena(i, tg)

# ---------- cartão de preço (vídeo 2) ----------
P0 = 47.0 + D - CORTE       # começa logo depois da última fala
PV = 0.3        # a locução do preço entra 0,3 s depois
PRECO_FIM = P0 + 9.2
def txt(d, x, y, s, f, cor, anchor='mm'): d.text((x, y), s, font=f, fill=cor, anchor=anchor)
def F(p, n): return ImageFont.truetype(p, max(2, int(n)))

def frame_preco(tg):
    tl = tg - P0
    last = S[-1]; ltl = P0 - last.t0
    bg = luz(fundo(LA, AZE, tl / 0.45, 1))
    if tl < 0.35:
        cx, cy, s, rz, ry = pose(last, ltl); cy += H * 1.2 * (tl / 0.35) ** 2
        img, key = last.scr(ltl)
        bg = desenha_cel(bg, celular(last.foto, img, key), pose_matrix(last.foto, cx, cy, s, rz, ry))
    fr = logo(bg, 0.1, tl, larg=280, y=190)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    def pop(t0, dur=0.45):
        p = (tl - t0) / dur; return 0 if p <= 0 else (eback(p, 2.0) if p < 1 else 1)
    a = pop(PV + 0.0)                                   # "Oferta por tempo limitado"
    if a > 0:
        f = F(SB_, 30 * a); tw = d.textlength('OFERTA POR TEMPO LIMITADO', font=f)
        d.rounded_rectangle((540 - tw / 2 - 30, 600 - 32 * a, 540 + tw / 2 + 30, 600 + 32 * a), int(32 * a), fill=CRM + (255,))
        txt(d, 540, 601, 'OFERTA POR TEMPO LIMITADO', f, AZE)
    b = pop(PV + 1.95)                                  # "de setenta e nove"
    if b > 0:
        f = F(SS, 46 * b); s1, s2, s3 = 'De ', 'R$ 69', ' por'
        w1, w2, w3 = d.textlength(s1, font=f), d.textlength(s2, font=f), d.textlength(s3, font=f)
        x0 = 540 - (w1 + w2 + w3) / 2; y = 720
        d.text((x0, y), s1, font=f, fill=CRM, anchor='lm'); d.text((x0 + w1, y), s2, font=f, fill=CRM, anchor='lm'); d.text((x0 + w1 + w2, y), s3, font=f, fill=CRM, anchor='lm')
        d.line((x0 + w1 - 4, y + 4, x0 + w1 + w2 + 4, y - 6), fill=AMA + (255,), width=7)
    c = pop(PV + 3.8, 0.5)                              # "por quarenta e sete reais"
    if c > 0:
        f47 = F(SX, 430 * c); w47 = d.textlength('37', font=f47)
        frs = F(SB_, 80 * c)
        y47 = 985
        txt(d, 540 + 12 + 30, y47 + 14, '37', f47, (20, 40, 120)); txt(d, 540 + 30, y47, '37', f47, AMA)
        d.text((540 + 30 - w47 / 2 - 14, y47 - 150 * c), 'R$', font=frs, fill=AMA, anchor='rm')
    for t0, yy, s_ in ((5.25, 1250, 'PAGAMENTO ÚNICO'), (6.2, 1340, 'SEM MENSALIDADE')):   # caixinhas brancas
        e = pop(PV + t0)
        if e > 0:
            f = F(SB_, 32 * e); tw = d.textlength(s_, font=f)
            d.rounded_rectangle((540 - tw / 2 - 32, yy - 34 * e, 540 + tw / 2 + 32, yy + 34 * e), int(34 * e), fill=CRM + (255,))
            txt(d, 540, yy + 1, s_, f, AZE)
    g = pop(PV + 6.5)
    if g > 0:
        bw, bh = 660 * g, 128 * g; y0 = 1500
        d.rounded_rectangle((540 - bw / 2 + 10, y0 - bh / 2 + 10, 540 + bw / 2 + 10, y0 + bh / 2 + 10), int(bh / 2), fill=(20, 40, 120, 255))
        d.rounded_rectangle((540 - bw / 2, y0 - bh / 2, 540 + bw / 2, y0 + bh / 2), int(bh / 2), fill=AMA + (255,), outline=(20, 40, 120, 255), width=7)
        txt(d, 540, y0 + 2, 'Toque no botão abaixo', F(SB_, 42 * g), AZE)
        bounce = abs(math.sin((tl - PV - 6.5) * 4.2)) * 24
        ya = 1615 + bounce; d.polygon([(505, ya), (575, ya), (540, ya + 52)], fill=CRM + (255,))
    return cola_rgba(fr, ov, 0, 0)


# ---------- fechamento sem preço (vídeo 1) ----------
F0 = 46.3 + D          # logo depois de "Abre direto no iPhone ou no Android"
CTA_V = 0.25           # a frase "Toca no botão aqui embaixo" entra 0,25 s depois
FIM_FIM = F0 + float(os.environ.get('CSD_FIMDUR', '3.6'))
def frame_fim(tg):
    tl = tg - F0
    last = S[-1]; ltl = F0 - last.t0
    bg = luz(fundo(LA, AZE, tl / 0.45, 1))
    if tl < 0.35:
        cx, cy, s, rz, ry = pose(last, ltl); cy += H * 1.2 * (tl / 0.35) ** 2
        img, key = last.scr(ltl)
        bg = desenha_cel(bg, celular(last.foto, img, key), pose_matrix(last.foto, cx, cy, s, rz, ry))
    fr = logo(bg, 0.1, tl, larg=560, y=620)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    def pop(t0, dur=0.45):
        p = (tl - t0) / dur; return 0 if p <= 0 else (eback(p, 2.0) if p < 1 else 1)
    e = pop(0.55)
    if e > 0:
        f = F(SS, 44 * e); txt(d, 540, 1090, 'Do zero aos 5K', f, CRM); txt(d, 540, 1150, 'sem dor no joelho', f, CRM)
    g = pop(CTA_V + 0.1)
    if g > 0:
        bw, bh = 660 * g, 128 * g; y0 = 1440
        d.rounded_rectangle((540 - bw / 2 + 10, y0 - bh / 2 + 10, 540 + bw / 2 + 10, y0 + bh / 2 + 10), int(bh / 2), fill=(20, 40, 120, 255))
        d.rounded_rectangle((540 - bw / 2, y0 - bh / 2, 540 + bw / 2, y0 + bh / 2), int(bh / 2), fill=AMA + (255,), outline=(20, 40, 120, 255), width=7)
        txt(d, 540, y0 + 2, 'Toque no botão abaixo', F(SB_, 42 * g), AZE)
        bounce = abs(math.sin((tl - CTA_V - 0.1) * 4.2)) * 24
        ya = 1555 + bounce; d.polygon([(505, ya), (575, ya), (540, ya + 52)], fill=CRM + (255,))
    return cola_rgba(fr, ov, 0, 0)
