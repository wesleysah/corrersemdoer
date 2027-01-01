"""Mix do motion da respiração: vozes secas (Fortão e Sonhador) + efeitos (repo + sintetizados) + trilha calma com ducking.
Normaliza em -14 LUFS com limitador."""
import sys, subprocess, wave, re, numpy as np
sys.path.insert(0, '/home/user/resp/tools'); sys.path.insert(0, '/home/claude/corrersemdoer/producao/mot2')
from musica import calma
import render as R
import tl
from tl import w, we
SR = 44100
DUR = R.DUR; N = int(DUR * SR); OFF = R.OFF
REPO = '/home/claude/corrersemdoer/producao/mot2/aud/'
AUD = '/home/user/resp/aud/'


def le(p, filt=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', p]
    if filt: cmd += ['-af', filt]
    raw = subprocess.run(cmd + ['-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, '<i2').astype(float) / 32768


def put(buf, x, v, g=1.0):
    i = int((v + OFF) * SR)
    if i < 0: x = x[-i:]; i = 0
    j = min(N, i + len(x))
    if j > i: buf[i:j] += x[:j - i] * g


tt = lambda d: np.arange(int(d * SR)) / SR


def corta(x, d):
    x = x[:int(d * SR)].copy(); f = int(0.06 * SR); x[-f:] *= np.linspace(1, 0, f); return x


def brilho(d=0.9):
    u = tt(d); s = np.zeros(len(u))
    for k_, m in enumerate([84, 88, 91, 96]):
        f = 440 * 2 ** ((m - 69) / 12); st = k_ * 0.07
        wv = (u >= st) * np.exp(-np.clip(u - st, 0, None) / 0.25)
        s += np.sin(2 * np.pi * f * u) * wv
    return s * 0.18


def passo(d=0.09):
    u = tt(d); rng = np.random.default_rng(3)
    f = 140 * np.exp(-u / 0.02) + 70; ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-u / 0.03) * 0.6 + rng.normal(0, 1, len(u)) * np.exp(-u / 0.006) * 0.3


def tique(f0=2300, d=0.05):
    u = tt(d); return np.sin(2 * np.pi * f0 * u) * np.exp(-u / 0.012) * 0.5


def bip():
    u = tt(0.04); g = np.where(u < 0.01, 0.0001 + (0.5 - 0.0001) * u / 0.01, 0.5 * (0.0001 / 0.5) ** ((u - 0.01) / 0.03))
    return np.sin(2 * np.pi * 1400 * u) * g


def ar(d=1.2, f_lo=600, f_hi=2400, sobe=True, seed=4):
    """sopro de ar (puxando ou soltando): ruído filtrado com envelope suave."""
    u = tt(d); rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, len(u))
    lo = np.convolve(n, np.ones(int(SR / f_hi)) / int(SR / f_hi), 'same')
    lo2 = np.convolve(n, np.ones(int(SR / f_lo)) / int(SR / f_lo), 'same')
    b = lo - lo2
    env = np.sin(np.pi * np.clip(u / d, 0, 1)) ** (1.2 if sobe else 2.0)
    return b * env * 0.9


def assobio(d=2.4):
    """nariz assobiando: seno agudo com vibrato, em sopros curtos."""
    u = tt(d)
    f = 1650 + 60 * np.sin(2 * np.pi * 6 * u)
    ph = 2 * np.pi * np.cumsum(f) / SR
    gate = np.clip(np.sin(2 * np.pi * u / 0.62), 0, 1) ** 2
    return np.sin(ph) * gate * np.minimum(1, u / 0.05) * 0.12


voz = np.zeros(N)
FX = ('highpass=f=80,equalizer=f=320:t=q:w=1:g=-2.5,'
      'agate=threshold=0.02:ratio=2.5:attack=2:release=90:range=0.3,'
      'acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=1.4')
tl.ARQ = {'fort': 'fortao_seco.wav', 'sonh': 'sonhador_seco.wav'}
for _q, _x in tl.faixas(OFF, N, FX).items(): voz += _x

wh, pop, selo, certo, erro = (le(REPO + f'{k}.mp3') for k in ('whoosh', 'pop', 'selo', 'certo', 'erro'))
pop, certo, erro = corta(pop, 0.2), corta(certo, 0.45), corta(erro, 0.45)
sfx = np.zeros(N)
CN = {c[0]: c for c in R.CENAS}

# trocas de cena
for nome, a_, b_, _ in R.CENAS[1:]: put(sfx, wh, a_ - 0.15, 0.9)
# s1: "Para." e o nariz assobiando
put(sfx, pop, w('Para') - 0.1, 0.8)
put(sfx, assobio(3.2), 0.0, 0.5)
put(sfx, brilho(), w('Não') + 0.05, 0.22)
put(sfx, erro, w('nariz') - 0.02, 0.35)
# s2: o ar entrando
put(sfx, pop, w('Correndo') - 0.1, 0.5)
put(sfx, pop, w('Quando') - 0.08, 0.5)
put(sfx, ar(1.0, 1500, 4000), w('sozinho') - 0.15, 0.22)
put(sfx, pop, w('sozinho') + 0.1, 0.45)
put(sfx, erro, w('conta') - 0.02, 0.3)
put(sfx, pop, w('Nariz', 9) - 0.08, 0.55)
put(sfx, ar(1.1, 500, 2600, seed=5), w('boca') - 0.1, 0.3)
put(sfx, pop, w('boca') + 0.15, 0.45)
put(sfx, certo, w('liberado') + 0.05, 0.35)
put(sfx, pop, w('Aaah', q='sonh') - 0.3, 0.5)
put(sfx, pop, w('desce', 13) - 0.45, 0.5)
put(sfx, ar(1.4, 400, 2000, seed=6), w('desce', 13), 0.25)
put(sfx, pop, w('traqueia') - 0.1, 0.45)
put(sfx, pop, w('pulmões') - 0.1, 0.5); put(sfx, brilho(), w('pulmões'), 0.25)
# s3: diafragma e barriga
put(sfx, pop, w('segredo') - 0.35, 0.55)
put(sfx, pop, w('Mão') - 0.1, 0.5)
put(sfx, pop, w('Puxou') - 0.05, 0.5)
put(sfx, pop, w('diafragma') - 0.1, 0.5)
put(sfx, ar(1.5, 400, 2200, seed=7), w('desce', 21) - 0.25, 0.3)
put(sfx, pop, w('Soltou') - 0.05, 0.5)
put(sfx, ar(1.3, 350, 1600, False, seed=8), w('ela', 23) - 0.2, 0.3)
put(sfx, pop, w('ombro') - 0.25, 0.5)
put(sfx, certo, w('ombro') + 0.1, 0.3)
put(sfx, erro, w('ombro') + 0.3, 0.28)
# s4: 3 e 2 nos passos
put(sfx, pop, w('puxa', 27) - 0.15, 0.5)
put(sfx, pop, w('solta', 28) - 0.15, 0.5)
for i, tp in enumerate(R.PASSOS):
    put(sfx, tique(1900 if i < 3 else 1500), tp, 0.5)
for tp in R.PAS4.pousos(CN['s4'][1] - 0.2, CN['s4'][2]):
    if all(abs(tp - e) > 0.1 for e in R.PASSOS): put(sfx, passo(), tp, 0.22)
    else: put(sfx, passo(), tp, 0.3)
put(sfx, ar(R.PASSOS[3] - R.PASSOS[0], 500, 2200, seed=9), R.PASSOS[0], 0.18)
put(sfx, ar(R.PASSOS[4] - R.PASSOS[3] + 0.56, 400, 1600, False, seed=10), R.PASSOS[3], 0.18)
# s5: correndo rápido demais, depois diminui
for tp in R.PAS5.pousos(CN['s5'][1] - 0.2, CN['s5'][2]):
    put(sfx, passo(), tp, 0.22)
put(sfx, pop, w('E', 33) - 0.1, 0.5)
put(sfx, pop, w('Não', 34.9) - 0.1, 0.5)
put(sfx, pop, w('velocidade') - 0.35, 0.6)
for a in (w('Eu', q='sonh'), w('tô', q='sonh'), w('ótimo', q='sonh')): put(sfx, pop, a - 0.05, 0.3)
put(sfx, pop, w('Se', 39.9) - 0.1, 0.5)
put(sfx, brilho(), w('diminui') + 0.1, 0.3)
# fecho
put(sfx, pop, CN['fecho'][1] + 0.05, 0.6)
put(sfx, pop, R.Bs.CTA2 - 0.1, 0.55)
put(sfx, bip(), R.Bs.TOQUE, 0.6)
put(sfx, pop, w('Começa', 46) - 0.2, 0.8); put(sfx, brilho(), w('Começa', 46), 0.3)

m = calma(DUR)
env = np.convolve(np.abs(voz), np.ones(int(.15 * SR)) / int(.15 * SR), 'same')
duck = 1 - 0.55 * np.clip(env / (env.max() * .25), 0, 1)
s = voz * 1.0 + sfx * 0.55 + m * 0.12 * duck
f = int(0.8 * SR); s[-f:] *= np.linspace(1, 0, f)
s /= np.abs(s).max() * 1.05
pre = AUD + 'mix_pre.wav'; lim = AUD + 'mix_lim.wav'
wv = wave.open(pre, 'wb'); wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR)
wv.writeframes((s * 32767).astype('<i2').tobytes()); wv.close()


def meas(p):
    r = subprocess.run(['ffmpeg', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])


g = 0.0
for _ in range(3):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={g:.2f}dB,alimiter=limit=0.84:attack=3:release=80:level=false', lim], check=True)
    i = meas(lim); g += (-14 - i)
    if abs(-14 - i) < 0.15: break
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', lim, '-ar', '44100', '-ac', '2', AUD + 'mix_new.wav'], check=True)
print('ok', DUR, i)
