"""Linha do tempo das falas (motion da respiração): trechos de arquivo entram no vídeo com deslocamento.
v = tempo do vídeo sem o OFF. Fortão (Bruno) dividido em 3 trechos, Sonhador (Zel) com 2 falas no meio."""
import os, json, subprocess, numpy as np
AUD = '/home/user/resp/aud/'
ARQ = {'fort': 'fortao.mp3', 'sonh': 'sonhador.mp3'}
TJ = json.load(open('/mnt/project-files/correr-sem-doer/motion/respiracao-fortao/fonte/audio/timings.json'))
# (quem, a, b, deslocamento)  a..b em tempo do arquivo (cortes em silêncios medidos com silencedetect)
CLIPS = [
    ('fort', 0.00, 11.56, 0.0),      # Para ... tá liberado.
    ('sonh', 0.00, 1.80, 11.69),     # Aaah... finalmente.
    ('fort', 11.60, 35.12, 2.09),    # O ar desce ... É a velocidade.
    ('sonh', 2.38, 4.66, 34.84),     # Eu... tô... ótimo.
    ('fort', 35.17, 43.886, 4.52),   # Se não sai uma frase inteira ... no seu ritmo.
]


def _words():
    out = []
    for q, key in (('fort', 'fortao'), ('sonh', 'sonhador')):
        for w_, a, b in TJ[key]['words']:
            for qq, ca, cb, d in CLIPS:
                if qq == q and ca - 0.05 <= a < cb:
                    out.append((q, w_, a + d, b + d)); break
    return sorted(out, key=lambda x: x[2])


WORDS = _words()


def w(txt, after=-9.0, q=None):
    for qq, w_, a, b in WORDS:
        if a >= after and (q is None or qq == q) and w_.strip('.,:!?').lower() == txt.lower():
            return a
    raise KeyError(txt)


def we(txt, after=-9.0, q=None):
    for qq, w_, a, b in WORDS:
        if a >= after and (q is None or qq == q) and w_.strip('.,:!?').lower() == txt.lower():
            return b
    raise KeyError(txt)


FIM = CLIPS[-1][2] + CLIPS[-1][3]
SR = 44100


def le(p, filt=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', p]
    if filt: cmd += ['-af', filt]
    raw = subprocess.run(cmd + ['-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, '<i2').astype(float) / 32768


def faixas(OFF, N, filt=None):
    tr = {q: np.zeros(N) for q in ARQ}
    cache = {}
    for q, a, b, d in CLIPS:
        p = AUD + ARQ[q]
        if q not in cache: cache[q] = le(p, filt)
        x = cache[q][int(a * SR):int(b * SR)].copy()
        f = int(0.015 * SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
        i0 = int((a + d + OFF) * SR)
        j = min(N, i0 + len(x)); tr[q][i0:j] += x[:j - i0]
    return tr


if __name__ == '__main__':
    import sys
    OFF, DUR = 0.25, float(sys.argv[1])
    N = int(DUR * SR)
    tr = faixas(OFF, N)
    env = {}
    hop = SR // 30
    for q, x in tr.items():
        n = N // hop
        r = np.sqrt(np.convolve(x ** 2, np.ones(int(0.05 * SR)) / int(0.05 * SR), 'same'))[:n * hop:hop]
        mx = np.percentile(r[r > 1e-4], 95) if (r > 1e-4).any() else 1
        env[q] = [round(float(min(1, v / mx)), 3) for v in r]
    json.dump(dict(env=env, fim=FIM), open('/home/user/resp/aud/tl.json', 'w'))
    for q, w_, a, b in WORDS: print(q, w_, round(a, 2), round(b, 2))
