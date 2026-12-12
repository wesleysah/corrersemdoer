import subprocess, numpy as np
SR = 44100
def le(p, filt=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', p]
    if filt: cmd += ['-af', filt]
    raw = subprocess.run(cmd + ['-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, '<i2').astype(float) / 32768


def put(buf, x, v, g=1.0):
    i = int((v + OFF) * SR)
    if i < 0: x = x[-i:]; i = 0
    j = min(N, i + len(x))
    if j > i: buf[i:j] += x[:j - i] * g


tt = lambda d: np.arange(int(d * SR)) / SR


def corta(x, d):
    x = x[:int(d * SR)].copy(); f = int(0.06 * SR); x[-f:] *= np.linspace(1, 0, f); return x


def brilho(d=0.9):
    u = tt(d); s = np.zeros(len(u))
    for k_, m in enumerate([84, 88, 91, 96]):
        f = 440 * 2 ** ((m - 69) / 12); st = k_ * 0.07
        wv = (u >= st) * np.exp(-np.clip(u - st, 0, None) / 0.25)
        s += np.sin(2 * np.pi * f * u) * wv
    return s * 0.18


def passo(d=0.09):
    u = tt(d); rng = np.random.default_rng(3)
    f = 140 * np.exp(-u / 0.02) + 70; ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-u / 0.03) * 0.6 + rng.normal(0, 1, len(u)) * np.exp(-u / 0.006) * 0.3


def tique(f0=2300, d=0.05):
    u = tt(d); return np.sin(2 * np.pi * f0 * u) * np.exp(-u / 0.012) * 0.5


def bip():
    u = tt(0.04); g = np.where(u < 0.01, 0.0001 + (0.5 - 0.0001) * u / 0.01, 0.5 * (0.0001 / 0.5) ** ((u - 0.01) / 0.03))
    return np.sin(2 * np.pi * 1400 * u) * g


def ar(d=1.2, f_lo=600, f_hi=2400, sobe=True, seed=4):
    """sopro de ar (puxando ou soltando): ruído filtrado com envelope suave."""
    u = tt(d); rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, len(u))
    lo = np.convolve(n, np.ones(int(SR / f_hi)) / int(SR / f_hi), 'same')
    lo2 = np.convolve(n, np.ones(int(SR / f_lo)) / int(SR / f_lo), 'same')
    b = lo - lo2
    env = np.sin(np.pi * np.clip(u / d, 0, 1)) ** (1.2 if sobe else 2.0)
    return b * env * 0.9


def assobio(d=2.4):
    """nariz assobiando: seno agudo com vibrato, em sopros curtos."""
    u = tt(d)
    f = 1650 + 60 * np.sin(2 * np.pi * 6 * u)
    ph = 2 * np.pi * np.cumsum(f) / SR
    gate = np.clip(np.sin(2 * np.pi * u / 0.62), 0, 1) ** 2
    return np.sin(ph) * gate * np.minimum(1, u / 0.05) * 0.12


