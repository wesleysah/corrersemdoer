"""Mix: narração + efeitos (repo + sintetizados) + trilha calma com ducking."""
import sys, subprocess, wave, numpy as np
sys.path.insert(0, '/home/user/m8/tools'); sys.path.insert(0, '/home/claude/wesleysah/corrersemdoer/producao/mot2')
from musica import calma
import render
SR = 44100
DUR = render.DUR; N = int(DUR * SR); OFF = render.OFF
REPO = '/home/claude/wesleysah/corrersemdoer/producao/mot2/aud/'
def le(p, filt=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', p]
    if filt: cmd += ['-af', filt]
    raw = subprocess.run(cmd + ['-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, '<i2').astype(float) / 32768
def put(buf, x, v, g=1.0):
    i = int((v + OFF) * SR)
    if i < 0: x = x[-i:]; i = 0
    j = min(N, i + len(x)); buf[i:j] += x[:j - i] * g
tt = lambda d: np.arange(int(d * SR)) / SR
def boing(f0=180, f1=420, d=0.55):
    u = tt(d); f = f0 + (f1 - f0) * (1 - np.exp(-u / 0.06)); f = f * (1 + 0.06 * np.sin(2 * np.pi * 14 * u) * np.exp(-u / 0.25))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + 0.25 * np.sin(2 * ph)) * np.exp(-u / 0.18) * np.minimum(1, u / 0.004) * 0.7
def thump(d=0.35):
    u = tt(d); f = 95 * np.exp(-u / 0.08) + 42; ph = 2 * np.pi * np.cumsum(f) / SR
    rng = np.random.default_rng(1)
    return np.sin(ph) * np.exp(-u / 0.1) * 0.9 + rng.normal(0, 1, len(u)) * np.exp(-u / 0.012) * 0.25
def brilho(d=0.9):
    u = tt(d); s = np.zeros(len(u))
    for k, m in enumerate([84, 88, 91, 96]):
        f = 440 * 2 ** ((m - 69) / 12); st = k * 0.07
        w = (u >= st) * np.exp(-np.clip(u - st, 0, None) / 0.25)
        s += np.sin(2 * np.pi * f * u) * w
    return s * 0.18
voz = np.zeros(N)
FX = 'highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2'
put(voz, le('/home/user/m8/aud/voz_raw.mp3', FX), 0)
put(voz, le('/home/user/m8/aud/cta_app.mp3', FX), render.CTA2)
wh, pop, selo, certo, erro = (le(REPO + f'{k}.mp3') for k in ('whoosh', 'pop', 'selo', 'certo', 'erro'))
sfx = np.zeros(N)
# cena 1
put(sfx, pop, 0.05, 1.1); put(sfx, boing(), 0.45, 0.7)
put(sfx, boing(150, 560, 0.7), 3.00, 0.9); put(sfx, pop, 3.20, 0.9)
put(sfx, pop, 5.50, 1.0); put(sfx, pop, 5.62, 0.8); put(sfx, wh, 5.80, 0.6)
# trocas de cena
for v in (6.62, 15.02, 23.12, 30.27, 37.67, 40.25, 43.25): put(sfx, wh, v - 0.1, 1.2)
# cena 2: motor
for v in (9.20, 9.75, 10.30): put(sfx, thump(0.3), v, 0.8)
put(sfx, brilho(), 10.75, 0.9); put(sfx, pop, 10.80, 0.8)
put(sfx, pop, 12.80, 1.0); put(sfx, brilho(), 13.60, 0.8)
# cena 3: 80/20
put(sfx, pop, 15.55, 1.1); put(sfx, wh, 18.55, 0.6); put(sfx, pop, 20.30, 1.0)
put(sfx, thump(0.4), 21.45, 1.1); put(sfx, pop, 21.95, 1.0)
# cena 4: escala
put(sfx, pop, 23.60, 1.0); put(sfx, brilho(), 24.75, 0.7); put(sfx, certo, 25.40, 0.4); put(sfx, pop, 25.45, 0.8)
put(sfx, boing(), 27.60, 0.8); put(sfx, pop, 28.40, 1.0)
# cena 5: erro comum
for v in (31.95, 32.40, 32.85): put(sfx, pop, v, 0.9)
put(sfx, erro, 33.20, 0.5); put(sfx, thump(0.5), 34.08, 1.1)
# cena 6
put(sfx, pop, 38.10, 0.9); put(sfx, boing(260, 520, 0.4), 39.92, 0.6)
# fecho
put(sfx, pop, render.FECHO - 0.10, 1.2); put(sfx, pop, render.CTA_V + 0.15, 1.0); put(sfx, selo, render.CTA_V + 0.80, 0.5)
C = render.CTA2
put(sfx, pop, C + 1.40, 1.1)
for i in range(3): put(sfx, certo, C + 2.05 + i * 0.52, 0.3)
put(sfx, selo, C + 3.95, 0.6); put(sfx, pop, C + 4.55, 0.9)
m = calma(DUR)
env = np.convolve(np.abs(voz), np.ones(int(.15 * SR)) / int(.15 * SR), 'same')
duck = 1 - 0.55 * np.clip(env / (env.max() * .25), 0, 1)
s = voz * 1.0 + sfx * 0.55 + m * 0.15 * duck
f = int(0.8 * SR); s[-f:] *= np.linspace(1, 0, f)
s /= np.abs(s).max() * 1.05
w = wave.open('/home/user/m8/aud/mix_pre.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((s * 32767).astype('<i2').tobytes()); w.close()
import json, re
def meas(p):
    r = subprocess.run(['ffmpeg', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
pre = '/home/user/m8/aud/mix_pre.wav'; lim = '/home/user/m8/aud/mix_lim.wav'
g = 0.0
for _ in range(3):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={g:.2f}dB,alimiter=limit=0.84:attack=3:release=80:level=false', lim], check=True)
    i = meas(lim); g += (-14 - i)
    if abs(-14 - i) < 0.15: break
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', lim, '-ar', '44100', '-ac', '2', '/home/user/m8/aud/mix_new.wav'], check=True)
print('ok', DUR)
