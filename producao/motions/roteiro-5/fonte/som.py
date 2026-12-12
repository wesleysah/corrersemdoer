"""Mix: narração + efeitos (repo + sintetizados) + trilha calma com ducking."""
import sys, subprocess, wave, numpy as np
sys.path.insert(0, '/home/user/m5/tools'); sys.path.insert(0, '/home/claude/wesleysah/corrersemdoer/producao/mot2')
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
put(voz, le('/home/user/m5/aud/voz_raw.mp3', 'highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2'), 0)
import os
if os.path.exists('/home/user/m5/aud/cta_raw.mp3'):
    put(voz, le('/home/user/m5/aud/cta_raw.mp3', 'highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2'), render.CTA_V)
wh, pop, selo, certo, erro = (le(REPO + f'{k}.mp3') for k in ('whoosh', 'pop', 'selo', 'certo', 'erro'))
sfx = np.zeros(N)
for v in (-0.05, 0.2): put(sfx, pop, v, 1.2)
put(sfx, selo, 1.25, 0.6)
put(sfx, boing(), 3.30, 0.9)
for v in (4.60, 9.62, 16.62, 23.40, 38.10): put(sfx, wh, v - 0.1, 1.3)
put(sfx, wh, 33.6, 1.0)
put(sfx, boing(260, 520, 0.4), 5.62, 0.6)
put(sfx, pop, 6.80, 1.0); put(sfx, pop, 8.30, 1.0)
put(sfx, thump(), 10.74, 1.0)
put(sfx, brilho(), 12.1, 1.0)
put(sfx, boing(150, 560, 0.7), 14.62, 1.0)
put(sfx, wh, 15.95, 0.9)
put(sfx, erro, 19.05, 0.5)
put(sfx, thump(0.5), 20.78, 1.3)
put(sfx, pop, 22.80, 1.2)
for v, vk in ((24.15, 25.75), (28.05, 28.45), (29.0, 29.35)): put(sfx, pop, v, 1.0); put(sfx, certo, vk, 0.35)
put(sfx, pop, 35.05, 1.0); put(sfx, pop, 36.52, 1.0)
put(sfx, pop, 38.45, 0.9); put(sfx, boing(), 39.45, 0.8)
f0 = render.FECHO - 0.25
put(sfx, wh, f0 - 0.3, 1.2); put(sfx, pop, f0, 1.2)
put(sfx, pop, f0 + 1.6, 0.9); put(sfx, pop, f0 + 1.78, 0.9); put(sfx, selo, render.CTA_V + 2.35, 0.6)
m = calma(DUR)
env = np.convolve(np.abs(voz), np.ones(int(.15 * SR)) / int(.15 * SR), 'same')
duck = 1 - 0.55 * np.clip(env / (env.max() * .25), 0, 1)
s = voz * 1.0 + sfx * 0.55 + m * 0.15 * duck
f = int(0.8 * SR); s[-f:] *= np.linspace(1, 0, f)
s /= np.abs(s).max() * 1.05
w = wave.open('/home/user/m5/aud/mix_pre.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((s * 32767).astype('<i2').tobytes()); w.close()
import json, re
def meas(p):
    r = subprocess.run(['ffmpeg', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
pre = '/home/user/m5/aud/mix_pre.wav'; lim = '/home/user/m5/aud/mix_lim.wav'
g = 0.0
for _ in range(3):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={g:.2f}dB,alimiter=limit=0.84:attack=3:release=80:level=false', lim], check=True)
    i = meas(lim); g += (-14 - i)
    if abs(-14 - i) < 0.15: break
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', lim, '-ar', '44100', '-ac', '2', '/home/user/m5/aud/mix_new.wav'], check=True)
print('ok', DUR)
