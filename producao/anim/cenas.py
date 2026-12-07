from anim import *
PB = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
AMA2 = (246, 205, 38)

def idle(t, amp=1.0):
    return dict(dy=14 * amp * math.sin(2 * math.pi * t / 3.1),
                ry=6.5 * amp * math.sin(2 * math.pi * t / 4.4 + 0.7),
                rz=1.3 * amp * math.sin(2 * math.pi * t / 5.3 + 1.9),
                s=1 + 0.008 * amp * math.sin(2 * math.pi * t / 1.9))

class C:
    def __init__(self, **k): self.__dict__.update(k)

def scr_corre(tl, k0=0):
    k = min(9, k0 + int(tl)); return tela_img(TL + f'corre_{k}.png'), f'corre{k}'
def scr_cam(tl):
    k = min(5, int(tl)); return tela_img(TL + f'caminha_{k}.png'), f'cam{k}'

def jornada(tl, dur):
    F = 6609 - 2556
    p = einout((tl - 0.5) / (dur - 1.2))
    off = F * (1 - p)                       # da largada (embaixo) até a chegada dos 5K
    return tela_scroll(TL + 'jornada_full.png', off), None
def forca(tl, dur):
    p = einout((tl - 0.8) / (dur - 1.4))
    return tela_scroll(TL + 'forca_full.png', 1227 * p, nav=False), None

S = [
 C(t0=0.0, t1=6.8, foto=7, bg=LA, ent='ramp', cx=540, cy=1080, s=0.86,
   scr=lambda tl: scr_corre(tl), logo=0.25),
 C(t0=6.8, t1=9.7, foto=5, bg=AZE, ent='dive', side=1,
   scr=lambda tl: (tela_img(SB + 'joelho_ob.png'), 'ob')),
 C(t0=9.7, t1=13.5, foto=10, bg=LA, ent='whip', side=1, troca=12.85 - 9.7, bg2=AZ,
   scr=lambda tl: scr_corre(tl, 7) if tl < 12.85 - 9.7 else scr_cam(tl - (12.85 - 9.7))),
 C(t0=13.5, t1=16.1, foto=7, bg=AMA2, ent='whip', side=-1,
   scr=lambda tl: (tela_img(SB + 'home2.png'), 'home2')),
 C(t0=16.1, t1=23.6, foto=10, bg=VDE, ent='whip', side=1,
   scr=lambda tl: jornada(tl, 7.5)),
 C(t0=23.6, t1=28.4, foto=5, bg=AZE, ent='whip', side=-1, push=0.15, tap=(25.4, '.opt', 1),
   scr=lambda tl: (tela_img(SB + 'check.png'), 'check')),
 C(t0=28.4, t1=33.5, foto=7, bg=AZ, ent='whip', side=1, push=0.12,
   scr=lambda tl: forca(tl, 5.1)),
 C(t0=33.5, t1=36.7, foto=10, bg=LA, ent='spin', side=-1, push=0.12,
   scr=lambda tl: (tela_img(SB + 'evo.png'), 'evo')),
 C(t0=36.7, t1=40.8, foto=5, bg=AZ, ent='whip', side=1,
   scr=lambda tl: (tela_img(SB + 'res.png'), 'res')),
 C(t0=40.8, t1=49.0, foto=7, bg=LA, ent='rise', side=-1, cx=540, cy=1080, s=0.86, pull=True, logo=41.0 - 40.8,
   scr=lambda tl: (tela_img(SB + 'home.png'), 'home')),
]
PRECO = C(t0=49.0, t1=54.5, bg=AZE)
for sc in S: sc.__dict__.setdefault('cx', 540); sc.__dict__.setdefault('cy', 960); sc.__dict__.setdefault('s', 1.0)

def pose(sc, tl):
    dur = sc.t1 - sc.t0
    i = idle(sc.t0 + tl)
    cx, cy, s, ry, rz = sc.cx, sc.cy + i['dy'], sc.s * i['s'], i['ry'], i['rz']
    if getattr(sc, 'push', 0): s *= 1 + sc.push * einout((tl - 0.5) / (dur - 0.8))
    if getattr(sc, 'pull', False): s *= 1.12 - 0.14 * einout(tl / dur)
    # pulso na batida do corte
    s *= 1 + 0.035 * math.exp(-tl / 0.18) * (tl > 0.5) if False else 1
    e = sc.ent; side = getattr(sc, 'side', 1)
    if e == 'whip':
        p = eexpo(tl / 0.6); cx += side * W * 1.25 * (1 - p); ry += side * 28 * (1 - p); rz += side * 7 * (1 - p)
    elif e == 'ramp':
        p = eout(tl / 1.1); cy += H * 0.9 * (1 - p); s *= 1 + 0.35 * (1 - p); ry += 30 * (1 - p); rz += -10 * (1 - p)
    elif e == 'dive':
        p = eexpo(tl / 0.7); s *= 0.45 + 0.55 * p; ry += 40 * (1 - p)
    elif e == 'spin':
        p = eout(tl / 0.9); ry += -88 * (1 - p) * math.cos(0)  # abre de lado até ficar de frente
        s *= 0.9 + 0.1 * p
    elif e == 'rise':
        p = eout(tl / 0.9); cy += H * 0.8 * (1 - p); rz += 8 * (1 - p)
    return cx, cy, s, rz, ry

def veloc_alta(sc, tl):
    return tl < {'whip': 0.45, 'ramp': 0.7, 'dive': 0.45, 'spin': 0.6, 'rise': 0.6}.get(sc.ent, 0)

def bg_de(i, tl):
    sc = S[i]
    if i > 0 and tl < 0.5:
        bg = fundo(S[i - 1].bg, sc.bg, tl / 0.45, getattr(sc, 'side', 1))
    else:
        bg = fundo(sc.bg)
    if getattr(sc, 'troca', None) is not None and tl >= sc.troca:
        bg = fundo(sc.bg, sc.bg2, (tl - sc.troca) / 0.4, 1)
    return luz(bg)

def frame_cena(i, tg):
    sc = S[i]; tl = tg - sc.t0
    fr = bg_de(i, tl)
    # celular anterior saindo
    if i > 0 and tl < 0.25 and sc.ent in ('whip', 'dive', 'spin', 'rise'):
        pv = S[i - 1]; ptl = pv.t1 - pv.t0
        cx, cy, s, rz, ry = pose(pv, ptl)
        q = (tl / 0.25) ** 2; side = getattr(sc, 'side', 1)
        if sc.ent == 'rise': cy -= H * 1.1 * q
        else: cx -= side * W * 1.3 * q; ry -= side * 25 * q
        img, key = pv.scr(ptl - 0.001)
        fr = desenha_cel(fr, celular(pv.foto, img, key), pose_matrix(pv.foto, cx, cy, s, rz, ry))
    cx, cy, s, rz, ry = pose(sc, tl)
    img, key = sc.scr(tl)
    Mf = pose_matrix(sc.foto, cx, cy, s, rz, ry)
    fr = desenha_cel(fr, celular(sc.foto, img, key), Mf)
    if getattr(sc, 'logo', None) is not None:
        fr = logo(fr, sc.logo, tl, y=95)
    if getattr(sc, 'tap', None):
        tt, sel, idx = sc.tap; b = BOX['check'][sel][idx]
        x, y = ponto(sc.foto, Mf, (b[0] + b[2] * 0.25) * 3, (b[1] + b[3] / 2) * 3)
        fr = toque(fr, x, y, (tg - tt) / 0.6)
    return fr

def frame(tg, i):
    sc = S[i]; tl = tg - sc.t0
    if veloc_alta(sc, tl):
        acc = None
        N = 9
        for k in range(N):
            f = frame_cena(i, tg + (k - (N - 1) / 2) / (N * FPS) * 1.4)
            acc = f if acc is None else acc + f
        return acc / N
    return frame_cena(i, tg)

# ---------- cartão de preço (versão com oferta) ----------
def txt(d, x, y, s, f, cor, anchor='mm'):
    d.text((x, y), s, font=f, fill=cor, anchor=anchor)

def frame_preco(tg):
    tl = tg - PRECO.t0
    last = S[-1]; ltl = last.t1 - last.t0
    bg = luz(fundo(LA, AZE, tl / 0.45, 1))
    if tl < 0.35:   # celular final sai por baixo
        cx, cy, s, rz, ry = pose(last, ltl); cy += H * 1.2 * (tl / 0.35) ** 2
        img, key = last.scr(ltl)
        bg = desenha_cel(bg, celular(last.foto, img, key), pose_matrix(last.foto, cx, cy, s, rz, ry))
    fr = logo(bg, 0.15, tl, larg=330, y=170)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    def pop(t0, dur=0.45):
        p = (tl - t0) / dur; return 0 if p <= 0 else (eback(p, 2.0) if p < 1 else 1)
    a = pop(0.35)
    if a > 0:   # selo
        f = ImageFont.truetype(PB, max(2, int(40 * a))); tw = d.textlength('POR TEMPO LIMITADO', font=f)
        d.rounded_rectangle((540 - tw / 2 - 34, 605 - 38 * a, 540 + tw / 2 + 34, 605 + 38 * a), int(38 * a), fill=CRM + (255,))
        txt(d, 540, 607, 'POR TEMPO LIMITADO', f, AZE)
    a2 = pop(0.55)
    if a2 > 0:
        f = ImageFont.truetype(PB, max(2, int(72 * a2))); tw = d.textlength('De R$ 79', font=f); td = d.textlength('De ', font=f)
        txt(d, 540, 740, 'De R$ 79', f, CRM)
        x0 = 540 - tw / 2 + td; d.line((x0 - 6, 746, 540 + tw / 2 + 8, 732), fill=AMA + (255,), width=9)
    b = pop(0.8, 0.55)
    if b > 0:
        f = ImageFont.truetype(PB, max(2, int(60 * b))); txt(d, 540, 835, 'por', f, CRM)
        f = ImageFont.truetype(PB, max(2, int(250 * b))); txt(d, 540 + 8, 980 + 10, 'R$ 47', f, (20, 40, 120))
        txt(d, 540, 980, 'R$ 47', f, AMA)
    c = pop(1.15)
    if c > 0:
        f = ImageFont.truetype(PB, max(2, int(58 * c))); txt(d, 540, 1165, 'Pagamento único', f, CRM); txt(d, 540, 1240, 'Sem mensalidade', f, CRM)
    e = pop(1.55)
    if e > 0:
        bw, bh = 720 * e, 150 * e; y0 = 1440
        d.rounded_rectangle((540 - bw / 2 + 12, y0 - bh / 2 + 12, 540 + bw / 2 + 12, y0 + bh / 2 + 12), int(bh / 2), fill=(20, 40, 120, 255))
        d.rounded_rectangle((540 - bw / 2, y0 - bh / 2, 540 + bw / 2, y0 + bh / 2), int(bh / 2), fill=AMA + (255,), outline=(20, 40, 120, 255), width=8)
        f = ImageFont.truetype(PB, max(2, int(54 * e))); txt(d, 540, y0 + 2, 'Toque no botão abaixo', f, AZE)
        bounce = abs(math.sin((tl - 1.55) * 4.2)) * 26
        ya = 1610 + bounce; d.polygon([(500, ya), (580, ya), (540, ya + 60)], fill=CRM + (255,))
    return cola_rgba(fr, ov, 0, 0)
