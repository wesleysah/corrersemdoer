"""Mix: narração + efeitos (repo + sintetizados) + trilha calma com ducking."""
import sys, subprocess, wave, numpy as np
sys.path.insert(0, '/home/user/r2/tools'); sys.path.insert(0, '/home/claude/wesleysah/corrersemdoer/producao/mot2')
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
put(voz, le('/home/user/r2/aud/voz_raw.mp3', FX), 0)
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
# cena 1
put(sfx, pop, -0.15, 0.7)
put(sfx, pop, M['zero'] - 0.15, 0.8)
put(sfx, pop, 2.65, 0.6)
for i in range(int((R.CENAS[0][2] - M['seguindo']) / 0.3)):
    put(sfx, passo(), M['seguindo'] + i * 0.3, 0.18)
put(sfx, pop, M['tres'] - 0.1, 0.8); put(sfx, brilho(), M['tres'] + 0.1, 0.3)
# trocas de cena
for nome, a_, b_, _ in R.CENAS[1:]: put(sfx, wh, a_ - 0.15, 1.1)
# semanas: barra crescendo e bip do app em cada troca corre/caminha
put(sfx, pop, M['corre1'] - 0.1, 0.6); put(sfx, bip(), M['corre1'], 0.7)
put(sfx, pop, M['caminha1'] - 0.1, 0.6); put(sfx, bip(), M['caminha1'], 0.7)
put(sfx, tique(), M['repete'], 0.5)
put(sfx, pop, M['parece'] - 0.1, 0.7); put(sfx, pop, M['proposito'] - 0.05, 0.8)
put(sfx, pop, M['dois4'] - 0.1, 0.6); put(sfx, bip(), M['dois4'], 0.7)
put(sfx, pop, M['caminhando4'] - 0.1, 0.6); put(sfx, bip(), M['caminhando4'], 0.7)
put(sfx, pop, M['correndo4'] - 0.05, 0.8)
put(sfx, pop, M['sete'] - 0.1, 0.6); put(sfx, bip(), M['sete'], 0.7); put(sfx, pop, M['correndo8'] - 0.1, 0.7)
put(sfx, wh, M['doze'] - 0.1, 0.6); put(sfx, pop, M['vinte'] - 0.1, 0.6)
put(sfx, certo, M['semparar'], 0.45); put(sfx, pop, M['semparar'] - 0.05, 0.8)
# semana 14: corrida até a chegada, festa
T5 = 25.9  # corredor entra na tela depois que a cena termina de entrar
for i in range(int((M['cinco2'] - T5) / 0.24)):
    put(sfx, passo(), T5 + i * 0.24, 0.28)
put(sfx, thump(0.4), M['cinco2'], 0.7); put(sfx, brilho(), M['cinco2'] + 0.05, 0.5)
put(sfx, pop, M['km'] - 0.1, 0.9); put(sfx, certo, M['km'] + 0.2, 0.5)
# toda semana
for i in range(7): put(sfx, pop, M['treinos'] - 0.2 + i * 0.06, 0.25)
for d in (0.25, 0.41, 0.57): put(sfx, pop, M['treinos'] + d, 0.5)
put(sfx, brilho(), M['descanso'], 0.3)
put(sfx, pop, M['repetir'] - 0.1, 0.7); put(sfx, certo, M['tudobem'] - 0.2, 0.45)
# fecho: telas do app com o bip de troca
put(sfx, pop, R.FECHO + 0.05, 1.0); put(sfx, pop, R.FECHO + 0.3, 0.8)
put(sfx, wh, R.T_CORRE - 0.05, 0.5)
for d in (0.0, 0.3, 0.6): put(sfx, bip(), R.T_CORRE + 0.2 + d, 0.8)
put(sfx, wh, R.T_CAMINHA - 0.05, 0.5)
for d in (0.0, 0.3, 0.6): put(sfx, bip(), R.T_CAMINHA + 0.2 + d, 0.8)
put(sfx, pop, M['comeca'] - 0.1, 1.0)
C = R.VOZ_DUR
m = calma(DUR)
env = np.convolve(np.abs(voz), np.ones(int(.15 * SR)) / int(.15 * SR), 'same')
duck = 1 - 0.55 * np.clip(env / (env.max() * .25), 0, 1)
s = voz * 1.0 + sfx * 0.55 + m * 0.15 * duck * np.where(np.arange(N) / SR - OFF > C + 1.6, 0.55, 1.0)
f = int(0.8 * SR); s[-f:] *= np.linspace(1, 0, f)
s /= np.abs(s).max() * 1.05
w = wave.open('/home/user/r2/aud/mix_pre.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((s * 32767).astype('<i2').tobytes()); w.close()
import json, re
def meas(p):
    r = subprocess.run(['ffmpeg', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
pre = '/home/user/r2/aud/mix_pre.wav'; lim = '/home/user/r2/aud/mix_lim.wav'
g = 0.0
for _ in range(3):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={g:.2f}dB,alimiter=limit=0.84:attack=3:release=80:level=false', lim], check=True)
    i = meas(lim); g += (-14 - i)
    if abs(-14 - i) < 0.15: break
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', lim, '-ar', '44100', '-ac', '2', '/home/user/r2/aud/mix_new.wav'], check=True)
print('ok', DUR)
