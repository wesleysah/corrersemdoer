"""Mix do motion 'Correr no calor': 5 vozes + efeitos + trilha calma com ducking, -14 LUFS."""
import sys, subprocess, wave, re, numpy as np
sys.path.insert(0, '/home/user/calor/tools'); sys.path.insert(0, '/home/claude/corrersemdoer/producao/mot2')
from musica import calma
import render_calor as R
import tl_calor as T
from tl_calor import M
from sinte import le, corta, brilho, passo, tique, bip, ar
SR = 44100
DUR = R.DUR; N = int(DUR * SR); OFF = R.OFF
REPO = '/home/claude/corrersemdoer/producao/mot2/aud/'
AUD = '/home/user/calor/aud/'


def put(buf, x, v, g=1.0):
    i = int((v + OFF) * SR)
    if i < 0: x = x[-i:]; i = 0
    j = min(N, i + len(x))
    if j > i: buf[i:j] += x[:j - i] * g


tt = lambda d: np.arange(int(d * SR)) / SR


def chiado(d=1.6, seed=11):
    """ovo fritando: estalinhos aleatórios sobre um chiado baixo."""
    u = tt(d); rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, len(u))
    hi = n - np.convolve(n, np.ones(8) / 8, 'same')
    s = hi * 0.12
    for t0 in rng.uniform(0, d - 0.02, 60):
        i = int(t0 * SR); k = int(0.006 * SR)
        s[i:i + k] += rng.normal(0, 1, k) * np.exp(-np.arange(k) / (0.0015 * SR)) * rng.uniform(0.3, 0.9)
    env = np.minimum(1, u / 0.15) * np.minimum(1, (d - u) / 0.4)
    return s * env


def sirene(d=1.2):
    u = tt(d); f = 880 + 220 * np.sign(np.sin(2 * np.pi * 1.6 * u))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.minimum(1, u / 0.05) * np.minimum(1, (d - u) / 0.3) * 0.18


FX = ('highpass=f=80,equalizer=f=320:t=q:w=1:g=-2.5,'
      'agate=threshold=0.02:ratio=2.5:attack=2:release=90:range=0.3,'
      'acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=1.4')
voz = np.zeros(N)
for _q, _x in T.faixas(OFF, N, FX).items(): voz += _x

wh, pop, selo, certo, erro = (le(REPO + f'{k}.mp3') for k in ('whoosh', 'pop', 'selo', 'certo', 'erro'))
pop, certo, erro = corta(pop, 0.2), corta(certo, 0.45), corta(erro, 0.45)
sfx = np.zeros(N)
CN = R.CN

for nome, a_, b_, _ in R.CENAS[1:]: put(sfx, wh, a_ - 0.15, 0.9)
# s1: Lampião chega andando, placa
for tp in R.PAS1.pousos(-0.6, M['mossoro'] + 0.1): put(sfx, passo(), tp, 0.25)
put(sfx, pop, M['mossoro'] - 0.1, 0.6)
# s2: correndo do sol
for tp in R.PAS2.pousos(CN['s2'][1], CN['s2'][2]): put(sfx, passo(), tp, 0.2)
put(sfx, pop, M['oxe'] - 0.15, 0.45); put(sfx, pop, M['mas'] - 0.1, 0.4)
# s3
put(sfx, pop, M['meiodia'] - 0.15, 0.45)
put(sfx, pop, M['sol_massa'], 0.4)
put(sfx, pop, M['rapaz_l'] - 0.15, 0.45)
# s3b: ovo fritando
put(sfx, pop, M['asfalto'] + 0.55, 0.5)
put(sfx, chiado(M['joe1_fim'] - M['asfalto'] - 0.2), M['asfalto'] + 0.6, 0.5)
# s4: relógio, termômetro, nascer e pôr do sol
put(sfx, pop, M['corri'] + 0.15, 0.5)
for i in range(4): put(sfx, tique(), M['corri'] + 0.5 + i * 0.25, 0.35)
put(sfx, pop, M['maxima'] - 0.1, 0.5)
put(sfx, ar(1.0, 600, 2600, seed=12), M['graus'] - 0.3, 0.2); put(sfx, pop, M['graus'] + 0.15, 0.5)
put(sfx, pop, M['cedinho'] + 0.05, 0.5); put(sfx, pop, M['tarde'] - 0.1, 0.5)
# s5: roupa
put(sfx, pop, M['promocao'] - 0.15, 0.45)
put(sfx, erro, M['roupa'] - 0.05, 0.3)
for key in ('roupa', 'bone', 'protetor'):
    a = M[key] + (0.45 if key == 'roupa' else 0.0)
    put(sfx, pop, a - 0.05, 0.45); put(sfx, certo, a + 0.25, 0.25)
# s6: água e ritmo
put(sfx, pop, M['sede'] - 0.15, 0.45)
put(sfx, selo, M['atrasou'] + 0.05, 0.6)
for key in ('antes', 'durante', 'depois'): put(sfx, pop, M[key] - 0.05, 0.5)
put(sfx, pop, M['nocalor'] - 0.05, 0.5)
put(sfx, ar(0.9, 400, 1800, False, seed=13), M['diminui'] + 0.1, 0.22)
put(sfx, pop, M['passo'] + 0.1, 0.45)
# s7: sinais
for key in ('tontura', 'enjoo', 'cabeca', 'caibra'): put(sfx, pop, M[key] - 0.05, 0.45)
put(sfx, pop, M['para'] + 0.35, 0.5); put(sfx, pop, M['agua'] - 0.05, 0.5)
put(sfx, pop, M['procura'] - 0.05, 0.5)
put(sfx, bip(), M['liga'] - 0.1, 0.6); put(sfx, sirene(), M['liga'] + 0.1, 0.5)
# s8
for tp in R.PAS8.pousos(CN['s8'][1], CN['s8'][2]): put(sfx, passo(), tp, 0.2)
put(sfx, pop, M['lampiao_s'] - 0.15, 0.45)
# fecho
put(sfx, brilho(), R.FECHO + 0.1, 0.3)
put(sfx, pop, M['nocsd'] + 0.5, 0.55)
for j, dt in R.SEL: put(sfx, tique(1800), R.T_SEMANA + dt, 0.45)
put(sfx, pop, R.T_LUGAR - 0.1, 0.4)
put(sfx, pop, R.T_BTN, 0.6); put(sfx, bip(), R.T_BTN + 0.3, 0.5)
put(sfx, pop, R.T_LAMP, 0.45); put(sfx, brilho(), R.T_LAMP + 0.45, 0.25)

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
