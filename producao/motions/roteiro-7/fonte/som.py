"""Mix: narração + efeitos (repo + sintetizados) + trilha calma com ducking. Roteiro 7."""
import sys, subprocess, wave, numpy as np
sys.path.insert(0, '/home/user/r7/tools'); sys.path.insert(0, '/home/claude/wesleysah/corrersemdoer/producao/mot2')
from musica import calma
import render as R
SR = 44100
DUR = R.DUR; N = int(DUR * SR); OFF = R.OFF
REPO = '/home/claude/wesleysah/corrersemdoer/producao/mot2/aud/'
AUD = '/home/user/r7/aud/'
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
def thump(d=0.3):
    u = tt(d); f = 95 * np.exp(-u / 0.08) + 42; ph = 2 * np.pi * np.cumsum(f) / SR
    rng = np.random.default_rng(1)
    return np.sin(ph) * np.exp(-u / 0.09) * 0.9 + rng.normal(0, 1, len(u)) * np.exp(-u / 0.01) * 0.2
def brilho(d=0.9):
    u = tt(d); s = np.zeros(len(u))
    for k, m in enumerate([84, 88, 91, 96]):
        f = 440 * 2 ** ((m - 69) / 12); st = k * 0.07
        w = (u >= st) * np.exp(-np.clip(u - st, 0, None) / 0.25)
        s += np.sin(2 * np.pi * f * u) * w
    return s * 0.18
def clank(d=0.6):
    """capacete batendo: metal curto com parciais inarmônicas."""
    u = tt(d); s = np.zeros(len(u))
    for f, a, dc in ((620, 1.0, 0.12), (1480, 0.6, 0.08), (2310, 0.4, 0.05), (3170, 0.25, 0.03)):
        s += a * np.sin(2 * np.pi * f * u) * np.exp(-u / dc)
    return s * 0.35 + thump(d) * 0.3
def rangido(d=0.5, f0=260, f1=420):
    """porta rangendo: dente de serra com glide e trêmulo, passado por um filtro simples."""
    u = tt(d); f = f0 + (f1 - f0) * u / d + 18 * np.sin(2 * np.pi * 23 * u)
    ph = np.cumsum(f) / SR; saw = 2 * (ph % 1) - 1
    env = np.minimum(1, u / 0.03) * np.minimum(1, (d - u) / 0.08) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 9 * u)))
    y = saw * env
    y = np.convolve(y, np.ones(5) / 5, 'same')
    return y * 0.22
def tique(d=0.03):
    u = tt(d); return np.sin(2 * np.pi * 2300 * u) * np.exp(-u / 0.006) * 0.5
def ploc(d=0.12):
    u = tt(d); f = 900 * np.exp(-u / 0.03) + 300; ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-u / 0.035) * 0.5
voz = np.zeros(N)
FX = 'highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2'
put(voz, le(AUD + 'voz_raw.mp3', FX), 0)
wh, pop, selo, certo, erro = (le(REPO + f'{k}.mp3') for k in ('whoosh', 'pop', 'selo', 'certo', 'erro'))
sfx = np.zeros(N)
T = R.T
# trocas de cena
for nome, a_, b_, _ in R.CENAS[1:]: put(sfx, wh, a_ - 0.15, 1.0)
# cena 1: escada
put(sfx, pop, T['dia'] - 0.1, 0.7)
for h in R.LANDS: put(sfx, thump(0.22), h - 0.02, 0.45); put(sfx, pop, h + 0.02, 0.3)
for h in R.LANDS2: put(sfx, thump(0.18), h - 0.02, 0.25)
put(sfx, clank(), T['radical'] - 0.3 + 0.4, 0.7)
put(sfx, pop, T['esporte'] - 0.05, 0.55)
put(sfx, pop, T['calma'] - 0.1, 0.6)
put(sfx, selo, T['nem'] - 0.08, 0.5)
# cena 2: normal e porta
put(sfx, pop, T['incomodo'] - 0.25, 0.7)
for key in ('um', 'pega', 'espalhado', 'melhora'): put(sfx, certo, T[key] - 0.1, 0.4)
put(sfx, pop, T['igual'] - 0.1, 0.6)
put(sfx, rangido(0.55, 240, 300), T['igual'] + 0.75, 0.8)
put(sfx, rangido(0.5, 300, 420), T['abriu'] - 0.05, 0.75)
put(sfx, rangido(0.45, 360, 520), T['vezes'] - 0.15, 0.55)
put(sfx, brilho(), T['destravou'] - 0.05, 0.5); put(sfx, selo, T['destravou'], 0.5)
# cena 3: alerta
put(sfx, pop, T['alerta'] - 0.2, 0.7)
put(sfx, ploc(), T['ponto'] - 0.05, 0.6)
for key in ('ponto', 'piora', 'naomelhora'): put(sfx, erro, T[key] - 0.1, 0.35)
put(sfx, erro, T['geralmente'] + 0.3, 0.35)
# cena 4: três sinais
put(sfx, pop, T['tres'] - 0.1, 0.7)
for key in ('piora2', 'muda', 'naomelhora2'): put(sfx, pop, T[key] - 0.12, 0.6)
# cena 5
put(sfx, pop, T['nesses'] - 0.1, 0.6)
put(sfx, certo, T['descansa'] - 0.12, 0.45); put(sfx, certo, T['procura'] - 0.12, 0.45)
put(sfx, pop, T['avaliar'] - 0.1, 0.6)
put(sfx, wh, T['bancar'] - 0.25, 0.5); put(sfx, brilho(), T['bancar'] - 0.1, 0.45)
put(sfx, pop, T['aumentar'] - 0.15, 0.6)
for n in range(12): put(sfx, tique(), T['aumentar'] + 0.2 + n * 0.13, 0.45)
put(sfx, pop, T['tempo'] - 0.1, 0.6)
# fecho
put(sfx, pop, R.FECHO + 0.05, 0.9)
put(sfx, pop, T['no'] - 0.1, 0.7)
put(sfx, pop, T['descanso'] - 0.1, 0.45)
put(sfx, pop, R.T_BTN, 1.0); put(sfx, brilho(), R.T_BTN + 0.15, 0.3)
put(sfx, tique(), T['corpo'] - 0.1, 0.4)
C = R.VOZ_DUR
m = calma(DUR)
env = np.convolve(np.abs(voz), np.ones(int(.15 * SR)) / int(.15 * SR), 'same')
duck = 1 - 0.55 * np.clip(env / (env.max() * .25), 0, 1)
s = voz * 1.0 + sfx * 0.55 + m * 0.15 * duck * np.where(np.arange(N) / SR - OFF > C + 0.6, 0.55, 1.0)
f = int(0.8 * SR); s[-f:] *= np.linspace(1, 0, f)
s /= np.abs(s).max() * 1.05
w = wave.open(AUD + 'mix_pre.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((s * 32767).astype('<i2').tobytes()); w.close()
import re
def meas(p):
    r = subprocess.run(['ffmpeg', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
pre = AUD + 'mix_pre.wav'; lim = AUD + 'mix_lim.wav'
g = 0.0
for _ in range(3):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={g:.2f}dB,alimiter=limit=0.84:attack=3:release=80:level=false', lim], check=True)
    i = meas(lim); g += (-14 - i)
    if abs(-14 - i) < 0.15: break
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', lim, '-ar', '44100', '-ac', '2', AUD + 'mix_new.wav'], check=True)
print('ok', DUR, 'LUFS', i)
