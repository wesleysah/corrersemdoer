"""Mix: narração + efeitos (repo + sintetizados) + trilha calma com ducking."""
import sys, subprocess, wave, numpy as np
sys.path.insert(0, '/home/user/cdm'); sys.path.insert(0, '/home/claude/wesleysah/corrersemdoer/producao/mot2')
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
put(voz, le('/mnt/project-files/correr-sem-doer/motion/correr-deixa-magrelo/fonte/voz_raw.mp3', FX), 0)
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
def tiro(d=0.5):
    """o 'PÁ!' da largada: estalo seco + cauda de ar."""
    u = tt(d); rng = np.random.default_rng(7)
    n = rng.normal(0, 1, len(u))
    n = n - np.convolve(n, np.ones(6) / 6, 'same')
    return n * (np.exp(-u / 0.012) * 0.9 + np.exp(-u / 0.09) * 0.25) + thump(d) * 0.5
def estalo(d=0.25):
    """a fita de chegada arrebentando."""
    u = tt(d); rng = np.random.default_rng(11)
    n = rng.normal(0, 1, len(u)); n = n - np.convolve(n, np.ones(3) / 3, 'same')
    return n * np.exp(-u / 0.03) * 0.6
# trocas de cena
for nome, a_, b_, _ in R.CENAS[1:]: put(sfx, wh, a_ - 0.15, 1.0)
# cena 1: o fortão passa, o cheinho cochicha
put(sfx, wh, 0.2, 0.55)
passos(R.PF1, 0.0, 2.4, 0.26)
put(sfx, pop, M['Se'] - 0.12, 0.6)
put(sfx, boing(300, 180, 0.45), M['sumir'] + 0.05, 0.3)
put(sfx, pop, M['Correr deixa magrelo'] - 0.05, 0.8)
# cena 2: o fininho
passos(R.PFINO, M['Aquele corpo fininho'], M['Não é você'], 0.18)
put(sfx, pop, M['maratona por dia'] - 0.6, 0.6)
put(sfx, thump(0.4), M['Não é você'], 0.8)
# cena 3: correr e força
put(sfx, pop, M['Correr e treinar força'], 0.7)
put(sfx, pop, M['Correr e treinar força'] + 0.1, 0.45); put(sfx, pop, M['Correr e treinar força'] + 0.9, 0.45)
put(sfx, brilho(), M['não brigam'], 0.45)
put(sfx, pop, M['Um ajuda o outro'] - 0.05, 0.6)
# cena 4: as plaquinhas
put(sfx, pop, M['Sabe o que deixa magrelo'] - 0.05, 0.6)
for key in ('Comer pouco', 'pouca proteína', 'zero musculação'): put(sfx, erro, M[key] - 0.1, 0.45)
put(sfx, selo, M['Aí sim'] - 0.08, 0.6)
# cena 5: a receita
put(sfx, pop, M['A receita é simples'], 0.6)
for key in ('comida de verdade', 'musculação na semana', 'corrida leve'): put(sfx, certo, M[key] - 0.12, 0.4)
put(sfx, pop, M['no seu plano'] - 0.08, 0.8)
# cena 6: o fortão passa o cheinho
passos(R.PFO6, M['E a força'], M['correr melhor'] + 0.8, 0.22)
put(sfx, wh, M['E a força'] + 0.2, 0.5)
put(sfx, pop, M['E a força'] + 1.3, 0.6)
put(sfx, brilho(), M['correr melhor'], 0.35)
# fecho
put(sfx, pop, R.FECHO + 0.05, 0.9)
put(sfx, selo, M['Dá, sim'] - 0.08, 0.6)
put(sfx, pop, M['Começa no seu ritmo'] - 0.15, 0.7)
put(sfx, pop, R.T_ZERO - 0.05, 0.6)
E_ = R.E
v_ = np.linspace(R.T_CINCO - 0.5, R.T_CINCO + 0.4, 2000)
pc = np.array([E_(R.seg(x, R.T_CINCO - 0.5, 0.9)) for x in v_])
for k in range(1, 14):
    j = np.argmax(pc >= (k + 0.5) / 14); put(sfx, bip(), v_[j], 0.45)
put(sfx, pop, M['Correr Sem Doer'] - 0.35, 1.0); put(sfx, brilho(), M['Correr Sem Doer'] - 0.2, 0.3)
C = R.VOZ_DUR
m = calma(DUR)
env = np.convolve(np.abs(voz), np.ones(int(.15 * SR)) / int(.15 * SR), 'same')
duck = 1 - 0.55 * np.clip(env / (env.max() * .25), 0, 1)
s = voz * 1.0 + sfx * 0.55 + m * 0.15 * duck * np.where(np.arange(N) / SR - OFF > C + 1.6, 0.55, 1.0)
f = int(0.8 * SR); s[-f:] *= np.linspace(1, 0, f)
s /= np.abs(s).max() * 1.05
w = wave.open('/home/user/cdm/aud/mix_pre.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((s * 32767).astype('<i2').tobytes()); w.close()
import json, re
def meas(p):
    r = subprocess.run(['ffmpeg', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
pre = '/home/user/cdm/aud/mix_pre.wav'; lim = '/home/user/cdm/aud/mix_lim.wav'
g = 0.0
for _ in range(3):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={g:.2f}dB,alimiter=limit=0.84:attack=3:release=80:level=false', lim], check=True)
    i = meas(lim); g += (-14 - i)
    if abs(-14 - i) < 0.15: break
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', lim, '-ar', '44100', '-ac', '2', '/home/user/cdm/aud/mix_new.wav'], check=True)
print('ok', DUR)
