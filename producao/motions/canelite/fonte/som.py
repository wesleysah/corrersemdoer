"""Mix: narração + efeitos (repo + sintetizados) + trilha calma com ducking."""
import sys, subprocess, wave, numpy as np
sys.path.insert(0, '/home/user/cn/tools'); sys.path.insert(0, '/home/claude/wesleysah/corrersemdoer/producao/mot2')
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
put(voz, le('/home/user/cn/aud/voz_raw.mp3', FX), 0)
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
def passos(pas, v0, v1, g=0.30, evita=()):
    for tp in pas.pousos(v0, v1):
        if all(abs(tp - e) > 0.12 for e in evita): put(sfx, passo(), tp, g)
M = R.M
# cena 1: tênis novo, a semana correndo
put(sfx, pop, -0.15, 0.8)
put(sfx, pop, M['reais'] - 0.1, 0.7); put(sfx, brilho(), M['etiqueta'], 0.4)
put(sfx, pop, M['agora'] - 0.1, 0.9)
passos(R.P1, M['segunda'] - 0.3, M['sabado'] - 0.45, 0.28)
for mk in ('segunda', 'terca', 'quarta', 'quinta', 'sexta'): put(sfx, pop, M[mk], 0.6)
# trocas de cena
for nome, a_, b_, _ in R.CENAS[1:]: put(sfx, wh, a_ - 0.15, 1.1)
# cena 2: sábado, a dor, o Joelho
put(sfx, pop, M['sabado'] - 0.05, 0.7)
put(sfx, thump(0.45), M['dor'], 1.2); put(sfx, boing(420, 150, 0.6), M['dor'] + 0.05, 0.6); put(sfx, pop, M['dor'] + 0.1, 0.7)
put(sfx, pop, M['canela1'], 0.5)
for i in range(3): put(sfx, passo(), M['joelho'] - 0.3 + i * 0.32, 0.35); put(sfx, tique(), M['joelho'] - 0.15 + i * 0.32, 0.25)
put(sfx, pop, M['naofui'] - 0.1, 0.9)
# cena 3: canelite
put(sfx, pop, M['canelite'], 0.7)
for mk in ('comum', 'comecando', 'aumenta'): put(sfx, pop, M[mk] - 0.1, 0.7)
put(sfx, pop, M['osso'], 0.6)
put(sfx, erro, M['impacto'] + 0.2, 0.4); put(sfx, pop, M['prontos'], 0.6)
# cena 4: o segredo
put(sfx, pop, M['segredo'], 0.7)
for d in (0.0, 0.3, 0.6): put(sfx, pop, M['tres'] + d, 0.6)
put(sfx, brilho(), M['descanso'], 0.4)
passos(R.P4, M['aos_poucos'], M['descansotreino'] + 0.4, 0.2)
put(sfx, certo, M['descansotreino'], 0.45); put(sfx, pop, M['forte'] - 0.1, 0.6)
# cena 5: o tênis
put(sfx, pop, M['etenis'] - 0.1, 0.8)
put(sfx, pop, M['ajuda'] - 0.1, 0.7); put(sfx, certo, M['ajuda'] + 0.3, 0.4)
put(sfx, thump(0.45), M['porvoce'], 1.1); put(sfx, selo, M['porvoce'] + 0.05, 0.6)
put(sfx, pop, M['acostuma'], 0.7); put(sfx, boing(300, 160, 0.6), M['acostuma'] + 0.3, 0.4)
# cena 6: profissional
put(sfx, pop, M['passa'] - 0.1, 0.8); put(sfx, pop, M['medico'] - 0.1, 0.6)
# fecho
put(sfx, pop, R.FECHO + 0.05, 1.0); put(sfx, pop, M['app'] + 0.2, 0.9)
for d in (0.0, 0.3, 0.6): put(sfx, bip(), M['semana'] + d, 0.8)
put(sfx, pop, M['lugar'] - 0.1, 0.8); put(sfx, brilho(), M['lugar'] + 0.25, 0.35)
put(sfx, pop, M['hoje'] - 0.1, 1.0)
C = R.VOZ_DUR
m = calma(DUR)
env = np.convolve(np.abs(voz), np.ones(int(.15 * SR)) / int(.15 * SR), 'same')
duck = 1 - 0.55 * np.clip(env / (env.max() * .25), 0, 1)
s = voz * 1.0 + sfx * 0.55 + m * 0.15 * duck * np.where(np.arange(N) / SR - OFF > C + 1.6, 0.55, 1.0)
f = int(0.8 * SR); s[-f:] *= np.linspace(1, 0, f)
s /= np.abs(s).max() * 1.05
w = wave.open('/home/user/cn/aud/mix_pre.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((s * 32767).astype('<i2').tobytes()); w.close()
import json, re
def meas(p):
    r = subprocess.run(['ffmpeg', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
pre = '/home/user/cn/aud/mix_pre.wav'; lim = '/home/user/cn/aud/mix_lim.wav'
g = 0.0
for _ in range(3):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={g:.2f}dB,alimiter=limit=0.84:attack=3:release=80:level=false', lim], check=True)
    i = meas(lim); g += (-14 - i)
    if abs(-14 - i) < 0.15: break
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', lim, '-ar', '44100', '-ac', '2', '/home/user/cn/aud/mix_new.wav'], check=True)
print('ok', DUR)
