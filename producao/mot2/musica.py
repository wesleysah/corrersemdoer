"""Trilha calma: pad suave + dedilhado leve (sem bateria)."""
import numpy as np
SR = 44100
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def calma(dur, bpm=84, seed=3):
    rng = np.random.default_rng(seed)
    n = int(dur * SR); out = np.zeros(n); beat = 60 / bpm; bar = 4 * beat
    prog = [[60, 64, 67, 72], [55, 62, 67, 71], [57, 60, 64, 69], [53, 60, 65, 69]]  # C G Am F
    def add(x, t):
        i = int(t * SR); j = min(n, i + len(x))
        if 0 <= i < n: out[i:j] += x[:j - i]
    k = 0; t = 0.0
    while t < dur:
        ch = prog[k % 4]
        L = bar + 1.0; tt = np.arange(int(L * SR)) / SR
        envp = np.minimum(1, tt / 0.6) * np.minimum(1, (L - tt) / 1.0)
        pad = sum(np.sin(2 * np.pi * hz(m) * tt + 0.3 * np.sin(2 * np.pi * 0.2 * tt)) + 0.3 * np.sin(2 * np.pi * hz(m) * 2.003 * tt) for m in ch)
        add(pad * envp * 0.045, t)
        bass = np.sin(2 * np.pi * hz(ch[0] - 24) * tt) * envp * 0.09
        add(bass, t)
        # dedilhado
        arp = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 12, ch[3] + 12, ch[2] + 12, ch[1] + 12, ch[2] + 12]
        for s, m in enumerate(arp):
            d = int(0.9 * SR); u = np.arange(d) / SR
            x = (np.sin(2 * np.pi * hz(m) * u) + 0.4 * np.sin(2 * np.pi * hz(m) * 2 * u) * np.exp(-u / 0.15)) * np.exp(-u / 0.35) * np.minimum(1, u / 0.004)
            add(x * 0.05 * (0.85 + 0.3 * rng.random()), t + s * beat / 2)
        t += bar; k += 1
    f = int(0.8 * SR); out[:f] *= np.linspace(0, 1, f)
    f = int(2.0 * SR); out[-f:] *= np.linspace(1, 0, f)
    return out / (np.abs(out).max() + 1e-9)
