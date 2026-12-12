"""Mix do roteiro 11: narração cortada em trechos, playlist sintetizada (160 bpm, sem marca), voz do app por cima com
a música abaixando, batida de cadência (bip do app) sincronizada com os pés, efeitos. Saída: aud/mix_new.wav, -14 LUFS."""
import sys, subprocess, wave, re, numpy as np
sys.path.insert(0, '/home/user/r11/tools')
import render as R
SR = 44100
DUR = R.DUR; N = int(DUR * SR); OFF = R.OFF
REPO = '/home/claude/wesleysah/corrersemdoer/producao/mot2/aud/'
rng = np.random.default_rng(11)


def le(p, filt=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', p]
    if filt: cmd += ['-af', filt]
    raw = subprocess.run(cmd + ['-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, '<i2').astype(float) / 32768


def put(buf, x, v, g=1.0):
    i = int(round((v + OFF) * SR))
    if i < 0: x = x[-i:]; i = 0
    j = min(N, i + len(x))
    if j > i: buf[i:j] += x[:j - i] * g


tt = lambda d: np.arange(int(d * SR)) / SR


def onepole(x, fc, hp=False):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.zeros_like(x); acc = 0.0
    for i in range(len(x)):
        acc = (1 - a) * x[i] + a * acc
        y[i] = acc
    return x - y if hp else y


def fade(x, a=0.012, b=0.012):
    x = x.copy(); na, nb = int(a * SR), int(b * SR)
    x[:na] *= np.linspace(0, 1, na); x[-nb:] *= np.linspace(1, 0, nb)
    return x


# ------------------------------------------------------------------ narração em trechos
FX = 'highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2'
FX_APP = FX + ',highpass=f=220,lowpass=f=6500,equalizer=f=2500:t=q:w=1.2:g=3'
raw = le('/home/user/r11/aud/voz_raw.mp3', FX)
raw_app = le('/home/user/r11/aud/voz_raw.mp3', FX_APP)
voz = np.zeros(N)
for nome, a, b, v0 in R.SEGS:
    src = raw_app if nome.startswith('J') else raw
    x = fade(src[int(a * SR):int(b * SR)])
    put(voz, x, v0, 1.08 if nome.startswith('J') else 1.0)

# ------------------------------------------------------------------ efeitos
wh, pop, selo, certo = (le(REPO + f'{k}.mp3') for k in ('whoosh', 'pop', 'selo', 'certo'))
sfx = np.zeros(N)


def passo(d=0.09, f0=140):
    u = tt(d); f = f0 * np.exp(-u / 0.02) + 70; ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-u / 0.03) * 0.6 + rng.normal(0, 1, len(u)) * np.exp(-u / 0.006) * 0.3


def tique(d=0.03, f=2300):
    u = tt(d); return np.sin(2 * np.pi * f * u) * np.exp(-u / 0.006) * 0.5


def bip():
    """o bip do app (metrônomo e trocas): seno 1400 Hz, 40 ms."""
    u = tt(0.04); g = np.where(u < 0.01, 0.0001 + (0.5 - 0.0001) * u / 0.01, 0.5 * (0.0001 / 0.5) ** ((u - 0.01) / 0.03))
    return np.sin(2 * np.pi * 1400 * u) * g


def toque_snd():
    u = tt(0.05); x = np.sin(2 * np.pi * 900 * u) * np.exp(-u / 0.01) * 0.5
    x[:len(tique(0.02, 3200))] += tique(0.02, 3200) * 0.4
    return x


def apaga_snd(d=0.6):
    u = tt(d); f = 300 * np.exp(-u / 0.25) + 60; ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-u / 0.2) * 0.5


M = R.M
# trocas de cena
for nome, a_, b_, _ in R.CENAS[1:]:
    put(sfx, wh, a_ - 0.15, 0.9)
# cena 1: passos do cheinho (travando nas olhadas) e o relógio saltando
for tp in R.PAS1.pousos(0.1, R.CENAS[0][2] - 0.1):
    put(sfx, passo(), tp, 0.22)
for a in R.LOOKS:
    put(sfx, pop, a, 0.7)
    for d in (0.1, 0.35, 0.6): put(sfx, tique(0.04, 1900), a + d, 0.5)
put(sfx, pop, M['não'] - 0.1, 0.5)
# cena 2: toques no celular
put(sfx, toque_snd(), R.T_TOCA_MUS, 0.9)
put(sfx, wh, R.T_ABRE, 0.35)
put(sfx, toque_snd(), R.T_PLAY, 0.9)
put(sfx, bip(), R.T_PLAYER + 0.1, 0.6)
# cena 3: tela apaga, celular vai pro canto, corredor de fone
put(sfx, apaga_snd(), R.T_APAGA, 0.6)
put(sfx, wh, R.T_GUARDA, 0.45)
for tp in R.PAS3.pousos(R.T_GUARDA + 0.4, R.CENAS[2][2]):
    put(sfx, passo(), tp, 0.16)
# cenas 4 e 5: bip do app antes da voz, Joelho aparecendo
put(sfx, pop, R.T_VOZ, 0.5)
for nome in ('J1', 'J2'):
    v0 = [s for s in R.SEGS if s[0] == nome][0][3]
    put(sfx, bip(), v0 + 0.02, 0.7)
put(sfx, pop, M['Agora'] - 0.1, 0.55); put(sfx, pop, M['Agora2'] - 0.1, 0.55)
put(sfx, pop, M['correr'] - 0.15, 0.4); put(sfx, pop, R.T_J2 - 0.15, 0.4)
put(sfx, pop, M['segue2'] - 0.1, 0.6)
# cena 6: botões pulsando, toque no 160, batida + pés no tempo
put(sfx, pop, R.T_BAT, 0.6)
for i in range(3): put(sfx, tique(0.03, 2000 + 300 * i), R.T_TRES + 0.18 * i, 0.45)
put(sfx, toque_snd(), R.T_TOQUE160, 0.9)
for b in R.BEATS:
    put(sfx, bip(), b, 1.0)
    if b > R.T_TOQUE160 + 0.6: put(sfx, passo(0.09, 120), b, 0.3)
# cena 7
put(sfx, pop, M['Semana'] - 0.1, 0.5); put(sfx, pop, M['Semana14'] - 0.1, 0.6)
put(sfx, certo, M['cá'] - 0.05, 0.45)
# fecho
put(sfx, pop, R.FECHO + 0.05, 0.9)
for i in range(2): put(sfx, pop, R.MF['vai'] + 0.35 + 0.15 * i, 0.5)
put(sfx, pop, R.MF['vai'] + 0.85, 0.8)


# ------------------------------------------------------------------ a playlist (genérica, 160 bpm, batida alinhada com o metrônomo)
def hz(m): return 440 * 2 ** ((m - 69) / 12)


BPM = 160.0
P = 60 / BPM
T0M = R.T_TOCA_MUS
# grade alinhada para cair em cima das batidas do app
g0 = R.BEATS[0] - P * np.ceil((R.BEATS[0] - T0M) / P)
mus = np.zeros(N)
u = tt(0.25)
kick = np.sin(2 * np.pi * np.cumsum(115 * np.exp(-u / 0.05) + 45) / SR) * np.exp(-u / 0.16)
u = tt(0.16)
sn = onepole(rng.normal(0, 1, len(u)), 1500, hp=True) * np.exp(-u / 0.05) * 0.5 + np.sin(2 * np.pi * 185 * u) * np.exp(-u / 0.04) * 0.5
u = tt(0.05)
hat = onepole(rng.normal(0, 1, len(u)), 7000, hp=True) * np.exp(-u / 0.012) * 0.35
CH = [(57, [57, 61, 64]), (64, [56, 59, 64]), (66, [57, 61, 66]), (62, [57, 62, 66])]    # A, E, F#m, D
fim = R.DUR - OFF
nb = int((fim - g0) / P) + 1
for i in range(nb):
    tb = g0 + i * P
    if tb < T0M - 0.01: continue
    bar = i // 4
    root, tri = CH[(bar // 2) % 4]
    if i % 2 == 0: put(mus, kick, tb, 0.9)
    if i % 4 == 2: put(mus, sn, tb, 0.55)
    put(mus, hat, tb, 0.35); put(mus, hat, tb + P / 2, 0.22)
    # baixo em semínimas
    u = tt(P * 0.95)
    f = hz(root - 24)
    bs = (np.sin(2 * np.pi * f * u) + 0.35 * np.sin(4 * np.pi * f * u)) * np.exp(-u / 0.22) * np.minimum(1, u / 0.005)
    put(mus, bs, tb, 0.42)
    # arpejo em colcheias
    for h in range(2):
        nt = tri[(i * 2 + h) % 3] + 12
        u = tt(P * 0.6)
        f = hz(nt)
        ar = (np.sin(2 * np.pi * f * u) + 0.2 * np.sin(6 * np.pi * f * u)) * np.exp(-u / 0.09) * np.minimum(1, u / 0.003)
        put(mus, ar, tb + h * P / 2, 0.13)
    # acorde (pad) a cada 2 compassos
    if i % 8 == 0:
        u = tt(P * 8)
        pad = sum(np.sin(2 * np.pi * hz(m) * u + k) for k, m in enumerate(tri)) / 3
        env = np.minimum(1, u / 0.25) * np.minimum(1, (P * 8 - u) / 0.3)
        put(mus, pad * env, tb, 0.16)
# entra no toque (corte seco, como quem dá play) e some no fim
i0 = int((T0M + OFF) * SR)
mus[:i0] = 0
mus[i0:i0 + int(0.03 * SR)] *= np.linspace(0, 1, int(0.03 * SR))

# ------------------------------------------------------------------ mix
tv = np.arange(N) / SR - OFF
env = np.convolve(np.abs(voz), np.ones(int(.15 * SR)) / int(.15 * SR), 'same')
side = 1 - 0.5 * np.clip(env / (env.max() * .25), 0, 1)
dk = np.array([R.duck(v) for v in tv[::441]])
dk = np.repeat(dk, 441)[:N]
dk = np.pad(dk, (0, N - len(dk)))
beat_dk = ((tv > R.T_TOQUE160 - 0.1) & (tv < R.T_BEAT1 + 0.3)).astype(float)
mlev = 0.21 * side * (1 - 0.65 * dk) * (1 - 0.35 * beat_dk)
# logo depois do play a música aparece um pouco antes de a narração voltar por cima
s = voz * 1.0 + sfx * 0.55 + mus * mlev
f = int(0.8 * SR); s[-f:] *= np.linspace(1, 0, f)
s /= np.abs(s).max() * 1.05
w = wave.open('/home/user/r11/aud/mix_pre.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((s * 32767).astype('<i2').tobytes()); w.close()


def meas(p):
    r = subprocess.run(['ffmpeg', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])


pre = '/home/user/r11/aud/mix_pre.wav'; lim = '/home/user/r11/aud/mix_lim.wav'
g = 0.0
for _ in range(4):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={g:.2f}dB,alimiter=limit=0.84:attack=3:release=80:level=false', lim], check=True)
    i = meas(lim); g += (-14 - i)
    if abs(-14 - i) < 0.15: break
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', lim, '-ar', '44100', '-ac', '2', '/home/user/r11/aud/mix_new.wav'], check=True)
print('ok', DUR, 'LUFS', i)
