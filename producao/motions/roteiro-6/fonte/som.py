"""Mix: narração + efeitos (repo + sintetizados) + trilha calma com ducking."""
import sys, subprocess, wave, numpy as np
sys.path.insert(0, '/home/user/m6/tools'); sys.path.insert(0, '/home/claude/wesleysah/corrersemdoer/producao/mot2')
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
put(voz, le('/home/user/m6/aud/voz_raw.mp3', FX), 0)
put(voz, le('/home/user/m6/aud/cta_app.mp3', FX), render.CTA2)
wh, pop, selo, certo, erro = (le(REPO + f'{k}.mp3') for k in ('whoosh', 'pop', 'selo', 'certo', 'erro'))
sfx = np.zeros(N)
def passo(d=0.09):
    u = tt(d); rng = np.random.default_rng(3)
    f = 140 * np.exp(-u / 0.02) + 70; ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-u / 0.03) * 0.6 + rng.normal(0, 1, len(u)) * np.exp(-u / 0.006) * 0.3
def tique(d=0.03):
    u = tt(d); return np.sin(2 * np.pi * 2300 * u) * np.exp(-u / 0.006) * 0.5
def bip():
    """o bip do app: seno 1400 Hz, sobe a 0,5 em 10 ms e cai exponencial até 40 ms."""
    u = tt(0.04); g = np.where(u < 0.01, 0.0001 + (0.5 - 0.0001) * u / 0.01, 0.5 * (0.0001 / 0.5) ** ((u - 0.01) / 0.03))
    return np.sin(2 * np.pi * 1400 * u) * g
# cena 1
put(sfx, pop, 0.05, 1.0); put(sfx, boing(), 0.40, 0.6); put(sfx, pop, 0.60, 0.9)
put(sfx, boing(150, 560, 0.6), 4.62, 0.8)
# trocas de cena
for v in (5.70, 10.18, 18.30, 25.74, 33.40, render.FECHO - 0.15): put(sfx, wh, v, 1.1)
# cena 2: cadência, pés no chão
put(sfx, pop, 6.10, 0.9); put(sfx, pop, 7.62, 0.9); put(sfx, pop, 8.88, 0.9)
x = 7.55
while x < 10.1: put(sfx, passo(), x, 0.45); x += 0.26
put(sfx, brilho(), 9.80, 0.6)
# cena 3: passada longa freia
put(sfx, wh, 13.40, 0.5); put(sfx, thump(0.35), 15.25, 1.0); put(sfx, erro, 15.32, 0.45)
put(sfx, pop, 16.48, 0.9); put(sfx, thump(0.45), 17.70, 1.2)
for tp in render.POUSOS:
    if min(abs(tp - 15.25), abs(tp - 17.70)) > 0.12: put(sfx, passo(), tp, 0.32)
# cena 4: um pouco mais de passos
put(sfx, pop, 19.20, 0.9); put(sfx, pop, 21.36, 0.9); put(sfx, wh, 22.65, 0.4)
put(sfx, certo, 24.68, 0.45); put(sfx, pop, 24.70, 0.7)
# cena 5: como medir
put(sfx, pop, 26.05, 0.9); put(sfx, pop, 28.00, 0.9); put(sfx, pop, 29.00, 0.9)
for i in range(40): put(sfx, tique(), render.CONT_T0 + (i + 0.5) * (render.CONT_T1 - render.CONT_T0) / 40, 0.35)
put(sfx, pop, 30.12, 1.0); put(sfx, pop, 30.72, 1.0); put(sfx, brilho(), 32.10, 0.8)
# cena 6
put(sfx, pop, 33.55, 0.9); put(sfx, boing(260, 520, 0.4), 33.70, 0.6)
# fecho
put(sfx, pop, render.FECHO - 0.10, 1.1); put(sfx, pop, render.CTA_V + 0.15, 1.0); put(sfx, selo, render.CTA_V + 0.80, 0.5)
C = render.CTA2
put(sfx, wh, C - 0.25, 0.8); put(sfx, pop, C + 0.15, 1.0)
for t0, _ in render.TOQUES: put(sfx, tique(0.04), t0, 0.8)
put(sfx, pop, C + 3.25, 0.8); put(sfx, pop, C + 4.45, 1.0); put(sfx, pop, C + 5.05, 0.9)
# bip da batida do app (som próprio, mais alto depois que a voz termina)
bat = np.zeros(N)
fim_voz = C + 5.45
for x, _ in render.BATIDAS: put(bat, bip(), x, 1.35 if x > fim_voz else 0.8)
m = calma(DUR)
env = np.convolve(np.abs(voz), np.ones(int(.15 * SR)) / int(.15 * SR), 'same')
duck = 1 - 0.55 * np.clip(env / (env.max() * .25), 0, 1)
s = voz * 1.0 + sfx * 0.55 + bat * 0.30 + m * 0.15 * duck * np.where(np.arange(N) / SR - OFF > C + 1.6, 0.55, 1.0)
f = int(0.8 * SR); s[-f:] *= np.linspace(1, 0, f)
s /= np.abs(s).max() * 1.05
w = wave.open('/home/user/m6/aud/mix_pre.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((s * 32767).astype('<i2').tobytes()); w.close()
import json, re
def meas(p):
    r = subprocess.run(['ffmpeg', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
pre = '/home/user/m6/aud/mix_pre.wav'; lim = '/home/user/m6/aud/mix_lim.wav'
g = 0.0
for _ in range(3):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={g:.2f}dB,alimiter=limit=0.84:attack=3:release=80:level=false', lim], check=True)
    i = meas(lim); g += (-14 - i)
    if abs(-14 - i) < 0.15: break
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', lim, '-ar', '44100', '-ac', '2', '/home/user/m6/aud/mix_new.wav'], check=True)
print('ok', DUR)
