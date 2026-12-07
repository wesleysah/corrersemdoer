import numpy as np, subprocess, sys
SR = 44100
rng = np.random.default_rng(7)

def env(n, a=0.005, r=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / r)

def bp_noise(n, f0, f1, q=6):
    """ruído com filtro passa-banda varrendo de f0 a f1 (whoosh)"""
    x = rng.standard_normal(n)
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / SR)
    # varredura aproximada: soma de janelas por blocos
    out = np.zeros(n); B = 1024
    for i in range(0, n, B // 2):
        p = i / n; fc = f0 * (f1 / f0) ** p
        seg = x[i:i + B]
        if len(seg) < 8: break
        S = np.fft.rfft(seg * np.hanning(len(seg))); ff = np.fft.rfftfreq(len(seg), 1 / SR)
        g = np.exp(-0.5 * (np.log(np.maximum(ff, 1) / fc) * q / 2) ** 2)
        out[i:i + len(seg)] += np.fft.irfft(S * g, len(seg))
    return out / (np.abs(out).max() + 1e-9)

def whoosh(dur=0.45, f0=300, f1=3500, vol=0.5):
    n = int(dur * SR); x = bp_noise(n, f0, f1)
    t = np.linspace(0, 1, n); e = np.sin(np.pi * t ** 0.7) ** 2
    return x * e * vol

def tick(vol=0.18):
    n = int(0.03 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * 2600 * t) * np.exp(-t / 0.006) * vol

def pop(f=520, vol=0.45, dur=0.14):
    n = int(dur * SR); t = np.arange(n) / SR
    fr = f * (1 + 1.6 * np.exp(-t / 0.02))
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * env(n, 0.002, 0.05) * vol

def click(vol=0.5):
    n = int(0.05 * SR); t = np.arange(n) / SR
    return (rng.standard_normal(n) * np.exp(-t / 0.004) * 0.6 + np.sin(2 * np.pi * 1800 * t) * np.exp(-t / 0.01)) * vol

def beep(f=880, dur=0.16, vol=0.35):
    n = int(dur * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t) * np.minimum(1, t / 0.005) * np.minimum(1, (dur - t) / 0.03) * vol

def bell(f=1318, vol=0.35, dur=1.4):
    n = int(dur * SR); t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t / (0.5 / m)) for m, a in [(1, 1), (2.01, .45), (3.03, .25), (4.2, .12)])
    return x / 1.8 * np.minimum(1, t / 0.002) * vol

def impact(vol=0.8):
    n = int(0.9 * SR); t = np.arange(n) / SR
    sub = np.sin(2 * np.pi * np.cumsum(55 + 90 * np.exp(-t / 0.05)) / SR) * np.exp(-t / 0.35)
    nz = rng.standard_normal(n) * np.exp(-t / 0.05) * 0.25
    return (sub + nz) * vol

def riser(dur=1.2, vol=0.35):
    n = int(dur * SR); x = bp_noise(n, 400, 6000, q=3)
    t = np.linspace(0, 1, n); return x * t ** 2.2 * vol

# ---------- trilha musical (110 bpm) ----------
def musica(dur, bpm=110):
    n = int(dur * SR); m = np.zeros(n); beat = 60 / bpm
    def add(x, t):
        i = int(t * SR); j = min(n, i + len(x))
        if i < n: m[i:j] += x[:j - i]
    kick = lambda: (lambda t: np.sin(2 * np.pi * np.cumsum(48 + 110 * np.exp(-t / 0.03)) / SR) * np.exp(-t / 0.18))(np.arange(int(.35 * SR)) / SR) * 0.9
    hat = lambda v: (lambda t: rng.standard_normal(len(t)) * np.exp(-t / 0.012))(np.arange(int(.05 * SR)) / SR) * v
    def clap():
        t = np.arange(int(.2 * SR)) / SR; x = rng.standard_normal(len(t))
        X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= np.exp(-0.5 * ((f - 1500) / 900) ** 2)
        return np.fft.irfft(X, len(x)) * 8 * np.exp(-t / 0.06) * 0.35
    notas = [45, 45, 41, 43]   # A, A, F, G (lá menor animado)
    hz = lambda k: 440 * 2 ** ((k - 69) / 12)
    nb = int(dur / beat) + 1
    for b in range(nb):
        t = b * beat
        add(kick(), t)
        if b % 2 == 1: add(clap(), t)
        add(hat(0.12), t + beat / 2); add(hat(0.06), t)
        bar = (b // 4) % 4; f = hz(notas[bar])
        # baixo em colcheias
        for k in (0, 0.5):
            tt = np.arange(int(beat * 0.45 * SR)) / SR
            add(np.tanh(2 * np.sin(2 * np.pi * f * tt)) * np.exp(-tt / 0.12) * 0.28, t + k * beat)
        # acorde em contratempo
        if b % 2 == 0:
            tt = np.arange(int(beat * 0.6 * SR)) / SR
            ch = sum(np.sign(np.sin(2 * np.pi * hz(notas[bar] + 24 + iv) * tt)) for iv in (0, 3 if bar < 2 else 4, 7)) / 3
            add(ch * np.exp(-tt / 0.09) * 0.06, t + beat * 0.5)
    m[:int(0.3 * SR)] *= np.linspace(0, 1, int(0.3 * SR))
    fade = int(1.2 * SR); m[-fade:] *= np.linspace(1, 0, fade)
    return m

def mix(dur, eventos):
    n = int(dur * SR); s = np.zeros(n)
    for t, x in eventos:
        i = int(t * SR); j = min(n, i + len(x))
        if 0 <= i < n: s[i:j] += x[:j - i]
    return s

def shutter(vol=0.6):
    n = int(0.25 * SR); t = np.arange(n) / SR
    x = rng.standard_normal(n) * (np.exp(-t / 0.012) + 0.6 * np.exp(-np.maximum(0, t - 0.07) / 0.015) * (t > 0.07))
    return x * vol

def eventos(com_preco):
    E = []
    fim = 47.0 if com_preco else 49.0
    E += [(0.0, whoosh(0.7, 200, 2500, 0.45)), (0.55, impact(0.35)), (0.25, pop(620, 0.4)), (0.4, bell(1568, 0.12))]
    E += [(k + 0.02, tick()) for k in range(1, 7)]
    for t in (6.75, 9.65, 13.45, 16.05, 23.55, 28.35, 36.65):
        E.append((t, whoosh(0.42, 350, 4200, 0.42)))
    E += [(6.8, pop(300, 0.3, 0.25))]
    E += [(k + 0.02, tick()) for k in (10.7, 11.7, 12.7)]
    E += [(12.85, beep(880)), (13.02, beep(1175))]
    E += [(17.0 + 0.8 * k, bell(1046 * 2 ** (k / 12 * 2), 0.10, 0.8)) for k in range(7)]
    E += [(t, click(0.5)) for t in (25.4, 26.25, 26.75)] + [(27.3, bell(988, 0.16)), (27.35, pop(520, 0.2))]
    E += [(29.2, whoosh(1.0, 2000, 900, 0.12))]
    E += [(33.45, whoosh(0.8, 250, 5000, 0.5)), (34.2, pop(440, 0.25))]
    E += [(33.85 + 0.07 * k, tick(0.10)) for k in range(18)]          # números contando
    E += [(34.0 + 0.09 * k, pop(500 + 40 * k, 0.12)) for k in range(8)]  # barras subindo
    E += [(37.75, riser(0.25, 0.2)), (37.95, shutter(0.7)), (37.97, bell(2637, 0.08, 0.5))]  # flash da foto
    E += [(39.6, riser(1.2, 0.3)), (40.8, impact(0.7)), (41.05, pop(620, 0.45)), (41.1, bell(1568, 0.18))]
    if com_preco:
        P = 47.0; V = P + 0.3
        E += [(P - 0.05, whoosh(0.5, 300, 4000, 0.45)), (V, pop(620, 0.35)), (V + 1.95, pop(520, 0.35)),
              (V + 3.25, impact(0.55)), (V + 3.27, bell(1318, 0.3)), (V + 3.35, bell(1975, 0.18)),
              (V + 4.9, pop(700, 0.35)), (V + 6.0, pop(800, 0.4))]
    return E

if __name__ == '__main__':
    com = sys.argv[1] == 'B'; dur = 55.6 if com else 49.0; out = sys.argv[2]; voz_arq = sys.argv[3]
    sfx = mix(dur, eventos(com))
    mus = musica(dur)
    # voz: para o ducking da música
    v = subprocess.run(['ffmpeg', '-v', 'error', '-i', voz_arq, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    voz = np.frombuffer(v, np.int16).astype(np.float64) / 32768
    voz = np.pad(voz, (0, max(0, int(dur * SR) - len(voz))))[:int(dur * SR)]
    e = np.convolve(np.abs(voz), np.ones(2205) / 2205, 'same')
    duck = np.clip(e / 0.02, 0, 1); duck = np.convolve(duck, np.ones(8820) / 8820, 'same')
    mus = mus * (0.55 - 0.33 * duck)
    bed = mus * 0.5 + sfx * 0.55
    bed = np.tanh(bed * 1.1) / 1.1
    st = np.stack([bed, bed], 1)
    (np.clip(st, -1, 1) * 32767).astype(np.int16).tofile(out + '.raw')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', out + '.raw', out], check=True)
