"""Mix: narração + efeitos (repo + sintetizados) + trilha calma com ducking."""
import sys, subprocess, wave, numpy as np
sys.path.insert(0, '/home/user/n42/tools'); sys.path.insert(0, '/home/claude/wesleysah/corrersemdoer/producao/mot2')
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
import tl
for _q, _x in tl.faixas(OFF, N, FX).items(): voz += _x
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

_rm = np.random.default_rng(11)
def tlim(f0, d=0.22):
    u = tt(d); s_ = np.zeros(len(u))
    for r, a, dec in ((1.0, 1.0, 0.09), (2.76, 0.55, 0.06), (5.40, 0.35, 0.04), (8.93, 0.2, 0.025)):
        f = f0 * r * (1 + _rm.uniform(-0.01, 0.01))
        s_ += a * np.sin(2 * np.pi * f * u + _rm.uniform(0, 6.28)) * np.exp(-u / dec)
    s_ += _rm.normal(0, 1, len(u)) * np.exp(-u / 0.003) * 0.25
    return s_ * np.minimum(1, u / 0.0008) * 0.32

def palma(d=0.12):
    u = tt(d); rng = np.random.default_rng(int(_rm.integers(1e6)))
    n = rng.normal(0, 1, len(u)); n = np.convolve(n, [1, -0.6], 'same')
    return n * (np.exp(-u / 0.012) + 0.4 * np.exp(-u / 0.04)) * 0.5
def risca(d=0.22):
    u = tt(d); rng = np.random.default_rng(5)
    n = rng.normal(0, 1, len(u)); n = n - np.convolve(n, np.ones(8) / 8, 'same')
    return n * np.minimum(1, u / 0.02) * np.exp(-u / 0.09) * 0.4
CN = {c[0]: c for c in R.CENAS}
# trocas de cena
for nome, a_, b_, _ in R.CENAS[1:]: put(sfx, wh, a_ - 0.15, 1.0)
# cena 1: trinta medalhas, máximo 28 km
put(sfx, pop, M['trinta'] - 0.1, 0.8)
for j in range(27):
    put(sfx, tlim(_rm.uniform(1900, 3100)), M['trinta'] + 0.05 + j * 0.045, 0.16)
put(sfx, pop, M['maximo'] - 0.12, 0.6)
put(sfx, wh, M['maximo'] + 0.3, 0.35)
put(sfx, pop, M['vinte8'] - 0.05, 0.7)
put(sfx, boing(300, 150, 0.6), M['vinte8'] + 0.1, 0.35)
put(sfx, pop, M['quero'] - 0.1, 0.6); put(sfx, pop, M['quero'] - 0.02, 0.8)
# cena 2: o Sonhador
put(sfx, pop, M['eu_so'] - 0.1, 0.6)
put(sfx, pop, M['uma'] - 0.05, 0.8); put(sfx, brilho(), M['uma'], 0.35)
put(sfx, pop, M['correr5'] - 0.05, 0.5); put(sfx, pop, M['sem_parar1'] - 0.1, 0.55)
# cena 3: as compras
put(sfx, pop, M['comprei'] - 0.1, 0.6)
for i in range(10): put(sfx, pop, M['dez'] - 0.05 + i * 0.07 + 0.12, 0.35)
put(sfx, pop, M['dez'] - 0.05, 0.5)
put(sfx, pop, M['vitamina'] - 0.08, 0.7); put(sfx, pop, M['whey'] - 0.08, 0.75)
put(sfx, pop, M['agora'] - 0.1, 0.6); put(sfx, brilho(), M['agora'] + 0.3, 0.4)
put(sfx, wh, R.SPR0 - 0.05, 0.6)
passos(R.PS3, R.SPR0, R.SPR1, 0.32)
put(sfx, thump(0.4), R.SPR1, 0.8)
put(sfx, boing(380, 140, 0.7), R.SPR1 + 0.05, 0.3)
put(sfx, erro, M['gemido'], 0.35)
# cena 4: Joelho e Corredor
put(sfx, pop, M['ei'] - 0.08, 0.8)
put(sfx, pop, M['comprou'] - 0.1, 0.45); put(sfx, pop, M['pra_mim'] - 0.1, 0.5)
passos(R.PC4, R.J_IN, M['tenis_se'] - 0.1, 0.22)
put(sfx, pop, M['tenis_se'] - 0.1, 0.6); put(sfx, pop, M['joelho_nao'] - 0.08, 0.6)
put(sfx, certo, M['joelho_nao'] + 0.3, 0.3)
put(sfx, pop, M['devagar'] - 0.05, 0.8)
# cena 5: só o celular, o app
put(sfx, pop, M['sem_rel'] - 0.1, 0.7); put(sfx, risca(), M['sem_rel'] + 0.35, 0.8)
put(sfx, erro, M['sem_rel'] + 0.42, 0.3)
put(sfx, pop, M['sem_dez'] - 0.1, 0.7); put(sfx, risca(), M['sem_dez'] + 0.35, 0.8)
put(sfx, erro, M['sem_dez'] + 0.42, 0.3)
put(sfx, pop, M['so_cel'] - 0.1, 0.7); put(sfx, certo, M['so_cel'] + 0.1, 0.4)
put(sfx, wh, R.ZOOM, 0.6)
for nome, t0 in R.TELAS: put(sfx, bip(), t0 + 0.05, 0.6)
for kk in ('corre', 'caminha', 'sem_pressa', 'se_corpo', 'plano_muda', 'tudo_certo', 'segue'):
    put(sfx, pop, M[kk] - 0.1, 0.35)
put(sfx, certo, M['segue'] - 0.02, 0.35)
# cena 6: a parte mais difícil
put(sfx, pop, M['e_ai'] - 0.1, 0.6)
put(sfx, pop, M['risada'] - 0.05, 0.6)
put(sfx, pop, M['calcar'] - 0.08, 0.7)
# cena 7: catorze semanas, chegada
put(sfx, pop, M['catorze'] - 0.05, 0.6)
for i in range(14): put(sfx, tique(), M['catorze'] + 0.1 + i * 0.12, 0.45)
put(sfx, brilho(), M['catorze'] + 1.75, 0.3)
put(sfx, wh, M['catorze_fim'] - 0.15, 0.5)
passos(R.PS7, R.RUN7, R.CHEGA, 0.3)
put(sfx, estalo(), R.CHEGA + 0.02, 0.8)
put(sfx, certo, R.CHEGA + 0.05, 0.45); put(sfx, brilho(), R.CHEGA + 0.1, 0.45)
put(sfx, pop, M['cinco_k'] - 0.08, 0.7); put(sfx, pop, M['sem_parar2'] - 0.08, 0.6)
put(sfx, tlim(2600), M['sem_parar2'] - 0.05, 0.4)
# cena 8: palmas da Maratonista
for i in range(14):
    put(sfx, palma(), M['cinco_pra'] - 0.25 + i * 0.227 + _rm.uniform(-0.01, 0.01), 0.55)
put(sfx, pop, M['cinco_pra'] - 0.08, 0.6); put(sfx, pop, M['q42_pra'] - 0.08, 0.6)
put(sfx, pop, M['cada'] - 0.1, 0.7); put(sfx, brilho(), M['cada'] + 0.6, 0.4)
put(sfx, pop, M['cada'] + 0.9, 0.5); put(sfx, pop, M['cada'] + 1.1, 0.5)
# fecho
for i in range(4): put(sfx, pop, M['qual'] + 0.3 + i * 0.14, 0.45)
put(sfx, pop, M['comeca'] - 0.1, 0.9); put(sfx, brilho(), M['comeca'] + 0.1, 0.3)
put(sfx, pop, M['alguem'] - 0.08, 0.7)
for i in range(10): put(sfx, pop, M['alguem'] - 0.1 + i * 0.05, 0.25)
m = calma(DUR)
env = np.convolve(np.abs(voz), np.ones(int(.15 * SR)) / int(.15 * SR), 'same')
duck = 1 - 0.55 * np.clip(env / (env.max() * .25), 0, 1)
s = voz * 1.0 + sfx * 0.55 + m * 0.15 * duck * 1.0
f = int(0.8 * SR); s[-f:] *= np.linspace(1, 0, f)
s /= np.abs(s).max() * 1.05
w = wave.open('/home/user/n42/aud/mix_pre.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((s * 32767).astype('<i2').tobytes()); w.close()
import json, re
def meas(p):
    r = subprocess.run(['ffmpeg', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
pre = '/home/user/n42/aud/mix_pre.wav'; lim = '/home/user/n42/aud/mix_lim.wav'
g = 0.0
for _ in range(3):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={g:.2f}dB,alimiter=limit=0.84:attack=3:release=80:level=false', lim], check=True)
    i = meas(lim); g += (-14 - i)
    if abs(-14 - i) < 0.15: break
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', lim, '-ar', '44100', '-ac', '2', '/home/user/n42/aud/mix_new.wav'], check=True)
print('ok', DUR)
