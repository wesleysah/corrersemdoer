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
# cena 1: a largada
put(sfx, pop, -0.15, 0.9)
for i in range(3): put(sfx, pop, M['Foi'] - 0.1 + i * 0.12, 0.45)
put(sfx, tiro(), M['largada'], 1.0); put(sfx, pop, M['largada'] + 0.02, 0.6)
put(sfx, wh, M['maratonista'] - 0.05, 0.5)
passos(R.PM, M['maratonista'], M['chegou'] + 0.5, 0.26)
# medalhas de metal batendo umas nas outras a cada passada da Maratonista
_rm = np.random.default_rng(11)
def tlim(f0, d=0.22):
    u = tt(d); s_ = np.zeros(len(u))
    for r, a, dec in ((1.0, 1.0, 0.09), (2.76, 0.55, 0.06), (5.40, 0.35, 0.04), (8.93, 0.2, 0.025)):
        f = f0 * r * (1 + _rm.uniform(-0.01, 0.01))
        s_ += a * np.sin(2 * np.pi * f * u + _rm.uniform(0, 6.28)) * np.exp(-u / dec)
    s_ += _rm.normal(0, 1, len(u)) * np.exp(-u / 0.003) * 0.25
    return s_ * np.minimum(1, u / 0.0008) * 0.32
for tp in R.PM.pousos(M['maratonista'], M['chegou'] + 0.5):
    for k_ in range(_rm.integers(2, 4)):
        put(sfx, tlim(_rm.uniform(1900, 3100)), tp + 0.03 + k_ * _rm.uniform(0.035, 0.07), _rm.uniform(0.22, 0.34))
put(sfx, certo, M['chegou'] - 0.05, 0.45); put(sfx, pop, M['chegou'] + 0.1, 0.7)
put(sfx, pop, M['Também'] - 0.05, 0.6)
put(sfx, pop, M['anos'] - 0.1, 0.5); put(sfx, pop, M['Normal'] - 0.05, 0.8)
# cena 2: o corredor, o sonhador
put(sfx, pop, M['corredor'] - 0.1, 0.7)
passos(R.PC2, M['corredor'], M['sonhador'] - 0.3, 0.24)
put(sfx, wh, M['tudo'], 0.35)
put(sfx, pop, M['Rápido'] - 0.1, 0.6); put(sfx, pop, M['demais'] - 0.1, 0.7)
put(sfx, boing(320, 160, 0.55), M['demais'] + 0.25, 0.35)
put(sfx, pop, M['sonhador'] - 0.15, 0.7)
passos(R.PS2, M['andou'] - 0.1, M['andou'] + 1.2, 0.35)
for i in range(4): put(sfx, tique(), M['centímetros'] - 0.2 + i * 0.07, 0.3)
put(sfx, pop, M['centímetros'] + 0.05, 0.6)
put(sfx, pop, M['Dois'] - 0.08, 1.0); put(sfx, boing(200, 460, 0.5), M['Dois'], 0.4)
put(sfx, brilho(), M['emoção'], 0.45)
# cena 3: metade da pista, o corredor para
put(sfx, pop, M['Opa'] - 0.05, 0.7)
passos(R.PC3, M['Opa'], M['parou'] + 0.3, 0.24)
put(sfx, boing(380, 140, 0.7), M['parou'] - 0.05, 0.45)
put(sfx, pop, M['parou'] + 0.25, 0.6)
put(sfx, pop, M['Acelerou'] - 0.1, 0.5); put(sfx, pop, M['cansou'] - 0.1, 0.5)
put(sfx, thump(0.45), M['Clássico'], 1.0); put(sfx, selo, M['Clássico'] + 0.02, 0.6)
# cena 4: quem não parou
put(sfx, pop, M['Sabe'] - 0.1, 0.7)
passos(R.PS4, M['Sabe'], M['Chegou'] - 0.5, 0.2)
put(sfx, pop, M['minuto'] - 0.1, 0.55); put(sfx, pop, M['caminhando'] - 0.1, 0.55)
put(sfx, pop, M['ritmo'] - 0.15, 0.7)
put(sfx, wh, M['Passou'] - 0.25, 0.45)
put(sfx, pop, M['Inacreditável'] - 0.08, 0.9); put(sfx, brilho(), M['Inacreditável'] + 0.05, 0.4)
# cena 5: chegou, segundo lugar
put(sfx, estalo(), M['Chegou'] + 0.05, 0.7)
put(sfx, pop, M['Chegou'] - 0.05, 1.0); put(sfx, certo, M['Chegou'] + 0.05, 0.5)
put(sfx, brilho(), M['Chegou'] + 0.1, 0.45)
put(sfx, pop, M['Segundo'] - 0.08, 0.8)
put(sfx, brilho(), M['feliz'], 0.35)
# cena 6: a moral
for i in range(3): put(sfx, pop, M['Corrida'] + 0.4 + i * 0.15, 0.5)
put(sfx, pop, M['Ganha'] - 0.15, 0.6)
put(sfx, brilho(), M['plano'] - 0.2, 0.4)
# fecho: tela do plano no app
put(sfx, pop, M['CorrerSD'] - 0.1, 1.0)
put(sfx, pop, M['zero'] - 0.15, 0.7)
E_ = R.E
v_ = np.linspace(M['cinco'] - 0.5, M['cinco'] + 0.4, 2000)
pc = np.array([E_(R.seg(x, M['cinco'] - 0.5, 0.9)) for x in v_])
for k in range(14):
    j = np.argmax(pc >= (k + 0.5) / 14); put(sfx, bip(), v_[j], 0.5)
put(sfx, pop, M['cinco'] + 0.2, 0.7)
put(sfx, pop, M['Começar'] - 0.15, 1.0); put(sfx, brilho(), M['Começar'] + 0.1, 0.3)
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
