import sys; sys.path.insert(0, '/home/claude/anim')
import numpy as np, subprocess, wave
from audio2 import SR, env, whoosh, tick, pop, click, bell, impact, riser, musica, mix, shutter, rng

DUR = 37.2; O = 0.4; F0 = 29.95
V = lambda v: v + O

def le(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, '<i2').astype(float) / 32768

def tum(vol=0.7):
    n = int(.28 * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * np.cumsum(60 + 70 * np.exp(-t / .025)) / SR) * np.exp(-t / .09)
    x += rng.standard_normal(n) * np.exp(-t / .012) * .35
    return x * vol

def erro(vol=0.32):
    n = int(.24 * SR); t = np.arange(n) / SR
    x = (np.sign(np.sin(2 * np.pi * 165 * t)) * .45 + np.sin(2 * np.pi * 123 * t)) * env(n, .003, .08)
    return x * vol

def boing(vol=0.35):
    n = int(.32 * SR); t = np.arange(n) / SR
    f = 300 + 500 * (1 - np.exp(-t / .05)) + 30 * np.sin(2 * np.pi * 18 * t) * np.exp(-t / .1)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .004, .12) * vol

def freio(vol=0.22):
    n = int(.6 * SR); t = np.arange(n) / SR
    f = 2300 - 500 * t + 60 * np.sin(2 * np.pi * 23 * t)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR)
    x += rng.standard_normal(n) * .25
    return x * np.minimum(1, t / .02) * np.minimum(1, (0.6 - t) / .15) * vol

def scratch(vol=0.4):
    n = int(.35 * SR); t = np.arange(n) / SR
    f = 900 * np.exp(-t / .12) + 80
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .3 + rng.standard_normal(n) * .5
    return x * env(n, .002, .1) * vol

# relógio do boneco (igual ao vídeo) -> pisadas
def rt(v):
    a, b, r0 = 3.2, 4.32, 6.88
    return min(v, a) + 0.45 * min(max(v - a, 0), b - a) + max(0, v - r0) + 2
ev = []
per = 0.28
def pisadas(v0, v1, som):
    v = v0; ant = rt(v0) % per
    while v < v1:
        v += 1 / 600; ph = rt(v) % per
        if ph < ant: ev.append((V(v), som()))
        ant = ph
pisadas(0, 4.32, lambda: tum(0.75))
pisadas(6.88, 10.6, lambda: tum(0.4))
pisadas(18.78, 20.4, lambda: tum(0.8))
pisadas(20.4, 21.4, lambda: tick(0.12))

ev += [(V(4.32), scratch()), (V(4.32), impact(0.55)), (V(4.32), shutter(0.35)),
       (V(4.95), whoosh(0.6, 200, 1400, 0.3)), (V(6.7), whoosh(0.55, 1400, 300, 0.28))]
for i, x in enumerate([6.88, 7.28, 7.44, 7.72, 7.84]): ev.append((V(x), pop(560 + 70 * i, 0.22, 0.12)))
ev += [(V(10.45), whoosh(0.4, 600, 3000, 0.25)), (V(10.85), pop(700, 0.28))]
tips = [(10.9, 11.32, 13.33, 14.16), (14.8, 15.04, 15.92, 16.6), (18.78, 19.2, 20.4, 20.85),
        (21.48, 21.58, 21.84, 22.02), (22.48, 22.56, 22.8, 23.1), (23.7, 24.3, 25.12, 26.35)]
for i, (s, x, sw, k) in enumerate(tips):
    if i > 0: ev.append((V(s - 0.3), whoosh(0.45, 500, 4200, 0.38)))
    ev.append((V(x), erro()))
    ev.append((V(sw - 0.02), boing(0.3)))
    ev.append((V(k), bell(1568, 0.26, 1.1)))
ev += [(V(12.08), freio()), (V(15.45), riser(0.5, 0.25))]
ev += [(V(27.0), whoosh(0.5, 2500, 400, 0.3)), (V(27.1), whoosh(2.3, 300, 900, 0.16)),
       (V(28.37), pop(820, 0.35)), (V(28.4), bell(1318, 0.24, 1.2)),
       (V(29.1), whoosh(0.5, 400, 4000, 0.4)), (V(29.35), pop(600, 0.25)), (V(29.5), pop(760, 0.25))]
ev += [(F0 + 0.1, whoosh(0.6, 300, 2500, 0.32)), (F0 + 2.55, whoosh(0.5, 2500, 300, 0.28))]
for i in range(3): ev.append((F0 + 2.75 + 0.08 * i, tick(0.2)))
ev += [(F0 + 4.6, impact(0.6)), (F0 + 4.6, click(0.45)), (F0 + 4.68, bell(1760, 0.22, 1.6))]
sfx = mix(DUR, ev)

voz = np.zeros(int(DUR * SR))
a = le('aud/voz.mp3'); cut = int(29.26 * SR); a = a[:cut].copy(); a[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR))
i = int(O * SR); voz[i:i + len(a)] += a
b = le('aud/fim.mp3'); i = int(F0 * SR); voz[i:i + len(b)] += b[:len(voz) - i]

m = np.zeros(int(DUR * SR)); ms = V(10.6); mm = musica(DUR - ms); m[int(ms * SR):int(ms * SR) + len(mm)] = mm
# abaixa a música sob a voz
envv = np.convolve(np.abs(voz), np.ones(int(.12 * SR)) / int(.12 * SR), 'same')
duck = 1 - 0.55 * np.clip(envv / (envv.max() * .25), 0, 1)
s = voz * 1.0 + sfx * 0.6 + m * 0.16 * duck
s /= np.abs(s).max() * 1.05
w = wave.open('aud/mix.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((s * 32767).astype('<i2').tobytes()); w.close()
print('ok', len(ev))
