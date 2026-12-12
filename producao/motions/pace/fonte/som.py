"""Mix: narração + efeitos (repo + sintetizados) + trilha calma com ducking."""
import sys, subprocess, wave, numpy as np
sys.path.insert(0, '/home/user/mp/tools'); sys.path.insert(0, '/home/claude/wesleysah/corrersemdoer/producao/mot2')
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
put(voz, le('/home/user/mp/aud/voz_raw.mp3', FX), 0)
put(voz, le('/home/user/mp/aud/cta_app.mp3', FX), render.CTA2)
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
R = render
C = R.CTA2
def passos(pas, v0, v1, g=0.30, evita=()):
    for tp in pas.pousos(v0, v1):
        if all(abs(tp - e) > 0.12 for e in evita): put(sfx, passo(), tp, g)
# cena 1: palco, personagens, balão, 'Aham', nuvem de dúvida
put(sfx, pop, 0.05, 0.9); put(sfx, pop, 0.27, 0.8); put(sfx, pop, 0.42, 0.8); put(sfx, boing(), 0.58, 0.5)
put(sfx, pop, 3.05, 0.5)
put(sfx, pop, 5.05, 0.9)
put(sfx, boing(150, 560, 0.6), 7.05, 0.8)
for d in (0.0, 0.18, 0.34): put(sfx, pop, 7.30 + d, 0.45)
# trocas de cena (o card entra com o whoosh)
for v in (8.80, 17.95, 28.47, 37.70, R.FECHO - 0.15): put(sfx, wh, v, 1.1)
# cena 2: o que é pace
passos(R.PAS2, 9.2, 15.35, 0.28)
for i in range(24): put(sfx, tique(), 9.95 + (i + 0.5) * (R.CRONO_B - 9.95) / 24, 0.35)
put(sfx, brilho(), R.CRONO_B, 0.7)
put(sfx, pop, 13.70, 0.9); put(sfx, pop, 15.40, 0.8)
put(sfx, wh, 16.10, 0.3); put(sfx, erro, 16.30, 0.45)
put(sfx, wh, 17.20, 0.3); put(sfx, erro, 17.40, 0.45)
# cena 3: a pegadinha (corrida e boletim)
put(sfx, pop, 20.55, 0.8); put(sfx, pop, 20.80, 0.8)
put(sfx, wh, R.RACE0 - 0.05, 0.4)
passos(R.PA3, R.RACE0, R.FIM_A + 0.3, 0.30); passos(R.PB3, R.RACE0, R.FIM_B + 0.3, 0.24)
put(sfx, certo, R.FIM_A, 0.5)
put(sfx, pop, 24.90, 0.9); put(sfx, thump(0.3), 26.90, 0.8); put(sfx, pop, 26.92, 0.6)
put(sfx, certo, 27.95, 0.5); put(sfx, pop, 28.05, 0.8)
# cena 4: o erro
put(sfx, erro, 29.40, 0.45)
passos(R.PVC, 29.0, R.FREEZE, 0.28); passos(R.PAM, 29.0, R.DASH, 0.22)
put(sfx, pop, 32.30, 0.8); put(sfx, pop, 33.75, 0.8)
put(sfx, wh, R.DASH, 0.9)
put(sfx, pop, 35.90, 0.8)
put(sfx, thump(0.45), R.FREEZE + 0.05, 1.1); put(sfx, selo, R.FREEZE + 0.20, 0.5)
# cena 5: teste da fala
put(sfx, pop, 38.10, 0.9); put(sfx, pop, 38.30, 0.7)
passos(R.P5, 38.3, R.FECHO - 0.3, 0.26)
put(sfx, certo, 40.95, 0.5)
put(sfx, pop, 43.70, 0.8); put(sfx, boing(420, 200, 0.5), R.DIMINUI, 0.6)
# fecho
put(sfx, pop, R.FECHO - 0.05, 1.0)
put(sfx, wh, C - 0.25, 0.7); put(sfx, pop, C + 0.15, 1.0)
put(sfx, tique(0.04), R.TOQUE, 0.8); put(sfx, certo, R.TOQUE + 0.05, 0.45)
put(sfx, pop, C + 3.50, 0.9); put(sfx, pop, C + 3.85, 0.8)
put(sfx, pop, C + 4.90, 1.0); put(sfx, pop, C + 5.45, 0.9)
m = calma(DUR)
env = np.convolve(np.abs(voz), np.ones(int(.15 * SR)) / int(.15 * SR), 'same')
duck = 1 - 0.55 * np.clip(env / (env.max() * .25), 0, 1)
s = voz * 1.0 + sfx * 0.55 + m * 0.15 * duck * np.where(np.arange(N) / SR - OFF > C + 1.6, 0.55, 1.0)
f = int(0.8 * SR); s[-f:] *= np.linspace(1, 0, f)
s /= np.abs(s).max() * 1.05
w = wave.open('/home/user/mp/aud/mix_pre.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((s * 32767).astype('<i2').tobytes()); w.close()
import json, re
def meas(p):
    r = subprocess.run(['ffmpeg', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
pre = '/home/user/mp/aud/mix_pre.wav'; lim = '/home/user/mp/aud/mix_lim.wav'
g = 0.0
for _ in range(3):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={g:.2f}dB,alimiter=limit=0.84:attack=3:release=80:level=false', lim], check=True)
    i = meas(lim); g += (-14 - i)
    if abs(-14 - i) < 0.15: break
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', lim, '-ar', '44100', '-ac', '2', '/home/user/mp/aud/mix_new.wav'], check=True)
print('ok', DUR)
