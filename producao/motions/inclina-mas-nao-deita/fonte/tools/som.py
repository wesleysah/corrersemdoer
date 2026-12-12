"""Mix: narração + efeitos (repo + sintetizados) + trilha calma com ducking."""
import sys, subprocess, wave, numpy as np
sys.path.insert(0, '/home/user/inc/tools'); sys.path.insert(0, '/home/claude/wesleysah/corrersemdoer/producao/mot2')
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
FX = ('highpass=f=80,equalizer=f=320:t=q:w=1:g=-2.5,'
      'agate=threshold=0.02:ratio=2.5:attack=2:release=90:range=0.3,'
      'acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=1.4')
import tl
# vozes secas: cauda de sala tirada (dereverb.py) antes da mixagem
tl.AUD = tl.AUD + 'seco/'
tl.ARQ = {q: a.replace('.mp3', '.wav') for q, a in tl.ARQ.items()}
for _q, _x in tl.faixas(OFF, N, FX).items(): voz += _x
wh, pop, selo, certo, erro = (le(REPO + f'{k}.mp3') for k in ('whoosh', 'pop', 'selo', 'certo', 'erro'))
def corta(x, d):
    # tira o rabo comprido dos efeitos (soava como eco junto da voz)
    x = x[:int(d * SR)].copy(); f = int(0.06 * SR); x[-f:] *= np.linspace(1, 0, f); return x
pop, certo, erro = corta(pop, 0.2), corta(certo, 0.45), corta(erro, 0.45)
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
def fungada(d=0.32):
    """a fungada do Sonhador cheirando o asfalto: ar filtrado subindo."""
    u = tt(d); rng = np.random.default_rng(21)
    n = rng.normal(0, 1, len(u)); n = n - np.convolve(n, np.ones(5) / 5, 'same')
    env = np.sin(np.pi * np.clip(u / d, 0, 1)) ** 1.5
    return n * env * 0.35
def trava(d=0.5):
    """o Sonhador travando reto feito poste: toc seco + mola curta."""
    return np.pad(thump(0.3), (0, int(d * SR)))[:int(d * SR)] * 0.7 + np.pad(boing(520, 260, 0.4), (0, int(d * SR)))[:int(d * SR)] * 0.25
def zumbido(d=0.9):
    """o poste acendendo: zum elétrico de 120 Hz que cresce e some."""
    u = tt(d); env = np.minimum(1, u / 0.15) * np.exp(-np.clip(u - 0.3, 0, None) / 0.25)
    return (np.sign(np.sin(2 * np.pi * 120 * u)) * 0.3 + np.sin(2 * np.pi * 240 * u) * 0.4) * env * 0.25
# trocas de cena
for nome, a_, b_, _ in R.CENAS[1:]: put(sfx, wh, a_ - 0.15, 1.0)
# cena 1: o vídeo que viralizou
put(sfx, pop, M['vi'] - 0.1, 0.6)
put(sfx, pop, M['viral'] - 0.08, 0.8); put(sfx, brilho(), M['viral'] + 0.05, 0.3)
put(sfx, pop, M['pra_correr'] - 0.1, 0.55)
put(sfx, boing(220, 440, 0.5), M['inclinar'] + 0.2, 0.25)
# cena 2: cheirando o asfalto, depois poste
passos(R.PC2, CN['s2'][1] - 0.3, R.PARA2, 0.26)
passos(R.PS2, CN['s2'][1] - 0.3, R.PARA2, 0.3)
put(sfx, pop, M['o_ta'] - 0.1, 0.7)
for k in range(3): put(sfx, fungada(), M['cheirando'] - 0.5 + k * 0.42, 0.5)
put(sfx, trava(), R.PARA2 + 0.05, 0.8)
put(sfx, pop, M['agora'] - 0.08, 0.7)
put(sfx, pop, M['poste'] - 0.12, 0.6); put(sfx, zumbido(), M['poste'], 0.5)
# cena 3: o Joelho de folga
put(sfx, pop, M['dessa'] - 0.08, 0.6)
put(sfx, pop, M['alivio'] - 0.08, 0.6)
put(sfx, pop, M['alivio'] + 0.1, 0.5); put(sfx, brilho(), M['alivio'] + 0.2, 0.25)
# cena 4: tornozelo x cintura
put(sfx, pop, M['segredo'] - 0.05, 0.8)
put(sfx, pop, M['tornozelo'] - 0.12, 0.6); put(sfx, certo, M['tornozelo'] + 0.6, 0.4)
put(sfx, pop, M['cintura'] - 0.12, 0.6); put(sfx, erro, M['cintura'] + 0.5, 0.35)
put(sfx, risca(), M['inteiro'] - 0.05, 0.4); put(sfx, risca(), M['inteiro'] + 0.5, 0.4)
put(sfx, pop, M['tabua'] - 0.08, 0.6)
put(sfx, pop, M['demais'] - 0.05, 0.6); put(sfx, boing(300, 140, 0.5), M['demais'] + 0.02, 0.3)
# cena 5: o teste
put(sfx, pop, M['teste'] - 0.05, 0.8)
put(sfx, pop, M['em_pe'] - 0.1, 0.55)
put(sfx, pop, R.CAI0 - 0.1, 0.55)
put(sfx, wh, R.CAI0 + 0.4, 0.25)
put(sfx, pop, M['quando'] - 0.08, 0.55)
passos(R.PS5, R.PASSO, CN['s5'][2], 0.3)
put(sfx, pop, M['essa'] - 0.08, 0.6); put(sfx, certo, M['essa'] + 0.1, 0.35)
put(sfx, pop, M['olha'] - 0.05, 0.5); put(sfx, pop, M['olha'] + 0.35, 0.6)
put(sfx, erro, M['nao_pe'] + 0.25, 0.3)
# cena 6: ficou leve; pouquinho x mergulho
passos(R.PS6, CN['s6'][1] - 0.3, CN['s6'][2], 0.28)
passos(R.PC6, CN['s6'][1] - 0.3, CN['s6'][2], 0.22)
put(sfx, pop, M['ue'] - 0.08, 0.6)
put(sfx, pop, M['leve'] - 0.08, 0.6); put(sfx, brilho(), M['leve'], 0.3)
put(sfx, pop, M['pouquinho2'] - 0.1, 0.6); put(sfx, certo, M['pouquinho2'] + 0.1, 0.3)
put(sfx, pop, M['mais'] - 0.08, 0.6)
put(sfx, wh, M['mergulho'] - 0.15, 0.35); put(sfx, erro, M['mergulho'] + 0.15, 0.3)
# fecho
put(sfx, pop, M['essa_e'] - 0.05, 0.7)
put(sfx, pop, M['essa_e'] + 1.0, 0.6); put(sfx, brilho(), M['essa_e'] + 1.1, 0.3)
put(sfx, pop, M['junto'] - 0.05, 0.6)
put(sfx, pop, M['comeca'] - 0.1, 0.9); put(sfx, brilho(), M['comeca'] + 0.1, 0.3)
m = calma(DUR)
env = np.convolve(np.abs(voz), np.ones(int(.15 * SR)) / int(.15 * SR), 'same')
duck = 1 - 0.55 * np.clip(env / (env.max() * .25), 0, 1)
s = voz * 1.0 + sfx * 0.55 + m * 0.12 * duck * 1.0
f = int(0.8 * SR); s[-f:] *= np.linspace(1, 0, f)
s /= np.abs(s).max() * 1.05
w = wave.open('/home/user/inc/aud/mix_pre.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((s * 32767).astype('<i2').tobytes()); w.close()
import json, re
def meas(p):
    r = subprocess.run(['ffmpeg', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
pre = '/home/user/inc/aud/mix_pre.wav'; lim = '/home/user/inc/aud/mix_lim.wav'
g = 0.0
for _ in range(3):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={g:.2f}dB,alimiter=limit=0.84:attack=3:release=80:level=false', lim], check=True)
    i = meas(lim); g += (-14 - i)
    if abs(-14 - i) < 0.15: break
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', lim, '-ar', '44100', '-ac', '2', '/home/user/inc/aud/mix_new.wav'], check=True)
print('ok', DUR)
