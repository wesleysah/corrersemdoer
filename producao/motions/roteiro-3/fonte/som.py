"""Mix: narração + efeitos (repo + sintetizados) + trilha calma com ducking."""
import sys, subprocess, wave, numpy as np
sys.path.insert(0, '/home/user/r3/tools'); sys.path.insert(0, '/home/claude/wesleysah/corrersemdoer/producao/mot2')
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
put(voz, le('/home/user/r3/aud/voz_raw.mp3', FX), 0)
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
for nome, a_, b_, _ in R.CENAS[1:]: put(sfx, wh, a_ - 0.15, 1.1)
def buzina(d=0.42):
    u = tt(d); f = 330
    w = np.sign(np.sin(2 * np.pi * f * u)) * 0.5 + np.sign(np.sin(2 * np.pi * f * 1.26 * u)) * 0.5
    w = np.convolve(w, np.ones(12) / 12, 'same')
    return w * np.minimum(1, u / 0.01) * np.minimum(1, (d - u) / 0.05) * 0.35
def ofego(d=0.5):
    """respiração ofegante: ruído filtrado com envelope de sopro."""
    u = tt(d); rng = np.random.default_rng(5)
    n = rng.normal(0, 1, len(u)); n = np.convolve(n, np.ones(8) / 8, 'same')
    return n * np.sin(np.pi * u / d) ** 2 * 0.5
# cena 1: título, corrida atrás do ônibus, 2 minutos, ufff
for i in range(5): put(sfx, pop, -0.2 + i * 0.11, 0.4)
put(sfx, buzina(), M['ônibus'] - 0.15, 0.55)
put(sfx, wh, M['perdeu'], 0.45)
passos(R.P1, -0.5, R.PARA1, 0.26)
put(sfx, pop, M['dois'] - 0.9, 0.6)
for i in range(9): put(sfx, tique(), M['dois'] - 0.6 + i * 0.1, 0.35)
put(sfx, erro, M['minutos'] + 0.05, 0.45)
put(sfx, boing(380, 140, 0.7), R.PARA1, 0.4)
for i in range(6): put(sfx, ofego(), R.PARA1 + 0.15 + i * 0.75, 0.35)
put(sfx, pop, M['sighs'] - 0.2, 0.7)
for i in range(4): put(sfx, pop, M['Quase'] - 0.1 + i * 0.12, 0.3)
put(sfx, pop, M['falta'] - 0.25, 0.35)
# cena 2: velocímetro desce, corredor leve, fôlego enchendo
put(sfx, pop, M['Primeiro'] + 0.1, 0.7)
v_ = np.arange(M['devagar'] - 0.35, M['devagar'] + 0.55, 0.06)
for x in v_: put(sfx, tique(), x, 0.22)
put(sfx, certo, M['devagar'] + 0.55, 0.35)
put(sfx, pop, M['devagar'] + 0.2, 0.6)
passos(R.P2, M['devagar'] + 0.2, R.CENAS[2][1], 0.18)
put(sfx, pop, M['corpo'] - 0.1, 0.5)
pr = [R.E(R.seg(x, M['acelerar'] - 0.3, 1.6)) for x in np.linspace(M['acelerar'] - 0.3, M['acelerar'] + 1.3, 2000)]
xs = np.linspace(M['acelerar'] - 0.3, M['acelerar'] + 1.3, 2000)
for k in range(5):
    j = int(np.argmax(np.array(pr) >= (k + 0.5) / 5)); put(sfx, bip(), xs[j], 0.45)
# cena 3: teste da conversa
put(sfx, pop, M['Segundo'] + 0.15, 0.6); put(sfx, pop, M['Segundo'] + 0.35, 0.5)
passos(R.P3, M['Segundo'] + 0.4, R.CENAS[3][1], 0.16)
put(sfx, pop, M['frase'] - 0.25, 0.7)
put(sfx, certo, M['certo'] - 0.15, 0.5)
put(sfx, pop, M['palavra'] - 0.15, 0.6); put(sfx, pop, M['solta'] - 0.15, 0.6)
put(sfx, boing(420, 180, 0.6), R.DIMINUI - 0.1, 0.4); put(sfx, pop, R.DIMINUI + 0.05, 0.7)
# cena 4: caminhar faz parte
put(sfx, pop, M['Terceiro'] + 0.15, 0.6); put(sfx, pop, M['Terceiro'] + 0.35, 0.5)
put(sfx, thump(0.45), M['NÃO'] - 0.1, 0.9); put(sfx, selo, M['NÃO'] - 0.08, 0.55)
passos(R.P4, M['Terceiro'] + 0.4, R.CENAS[4][1], 0.18)
for c in range(2):
    for kk, off in ((0, 0), (1, 1)):
        put(sfx, bip(), R.B0 + (c * 3 + off) * R.UNIT, 0.4)
put(sfx, pop, M['tempo'] - 0.3, 0.45); put(sfx, pop, M['fôlego'] - 0.3, 0.45)
put(sfx, brilho(), M['cresce'], 0.35)
# cena 5: o app no ouvido
put(sfx, pop, M['treino'] - 0.1, 0.9)
put(sfx, pop, M['ouvido'] - 0.25, 0.6)
for x in (R.T_CORRE, R.T_ANDA, R.T_LEVE):
    put(sfx, bip(), x, 0.7); put(sfx, bip(), x + 0.12, 0.7)
    put(sfx, wh, x - 0.05, 0.35)
# fecho
put(sfx, pop, R.FECHO + 0.05, 0.9)
put(sfx, pop, M['você'] + 0.25, 0.6); put(sfx, pop, M['você'] + 0.4, 0.6)
put(sfx, tique(), M['começando'] - 0.1, 0.6); put(sfx, pop, M['começando'] - 0.1, 0.5)
put(sfx, tique(), M['boa'] - 0.1, 0.6); put(sfx, pop, M['boa'] - 0.1, 0.5)
put(sfx, brilho(), M['ritmo3'] - 0.1, 0.35)
put(sfx, pop, M['Começa'] - 0.15, 1.0); put(sfx, brilho(), M['Começa'] + 0.1, 0.3)
C = R.VOZ_DUR
m = calma(DUR)
env = np.convolve(np.abs(voz), np.ones(int(.15 * SR)) / int(.15 * SR), 'same')
duck = 1 - 0.55 * np.clip(env / (env.max() * .25), 0, 1)
s = voz * 1.0 + sfx * 0.55 + m * 0.15 * duck * np.where(np.arange(N) / SR - OFF > C + 1.6, 0.55, 1.0)
f = int(0.8 * SR); s[-f:] *= np.linspace(1, 0, f)
s /= np.abs(s).max() * 1.05
w = wave.open('/home/user/r3/aud/mix_pre.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((s * 32767).astype('<i2').tobytes()); w.close()
import json, re
def meas(p):
    r = subprocess.run(['ffmpeg', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
pre = '/home/user/r3/aud/mix_pre.wav'; lim = '/home/user/r3/aud/mix_lim.wav'
g = 0.0
for _ in range(3):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={g:.2f}dB,alimiter=limit=0.84:attack=3:release=80:level=false', lim], check=True)
    i = meas(lim); g += (-14 - i)
    if abs(-14 - i) < 0.15: break
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', lim, '-ar', '44100', '-ac', '2', '/home/user/r3/aud/mix_new.wav'], check=True)
print('ok', DUR)
