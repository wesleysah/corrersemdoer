"""Linha do tempo das falas do motion 'Correr no calor' (Lampião e o sol).
CLIPS: (quem, a, b, deslocamento), a..b em tempo do arquivo; v = tempo do vídeo sem o OFF.
Cortes nos silêncios medidos com silencedetect (-36 dB e -30 dB). Sem tempos por palavra: as marcas M
vêm dos silêncios entre frases e trechos."""
import json, subprocess, numpy as np
VZ = '/mnt/project-files/correr-sem-doer/motion/correr-no-calor/vozes/'
AUD = '/home/user/calor/aud/'
ARQ = {'nar': 'brutos/narrador.mp3', 'son': 'tratadas/sonhador_seco.wav', 'cor': 'brutos/corredor.mp3',
       'joe': 'brutos/joelho.mp3', 'lam': 'brutos/lampiao.mp3'}
CLIPS = [
    ('nar', 0.00, 4.62, 0.30),     # Junho de 1927. O bando de Lampião chegou em Mossoró...
    ('nar', 5.16, 6.19, 0.04),     # ...e saiu correndo.
    ('lam', 0.00, 6.53, 6.45),     # Ôxe, Mossoró me botou pra correr, mas não foi outra coisa não, foi só esse sol quente.
    ('son', 0.00, 3.22, 13.40),    # Meio-dia em ponto, rapaz! Sol massa pra correr!
    ('lam', 8.34, 12.28, 8.56),    # Rapaz... nem eu tive coragem disso.
    ('joe', 0.00, 3.65, 21.10),    # O asfalto tá fritando ovo, e quem paga a conta sou eu.
    ('cor', 0.00, 11.00, 25.10),   # Eu corri às cinco e meia ... fim da tarde.
    ('son', 3.63, 4.65, 32.87),    # Tava na promoção.
    ('cor', 11.34, 13.98, 26.46),  # Roupa leve e clara, boné e protetor.
    ('son', 5.00, 6.50, 35.80),    # Água só quando der sede.
    ('cor', 14.36, 22.11, 28.19),  # Aí já atrasou ... cansa bem mais.
    ('joe', 4.06, 7.83, 46.64),    # E se bater tontura, enjoo, dor de cabeça ou cãibra?
    ('cor', 22.42, 30.51, 32.33),  # Para na hora ... liga 192.
    ('son', 6.84, 9.93, 56.36),    # Lampião correu de Mossoró. Eu agora corro do sol.
    ('nar', 6.80, 15.13, 59.80),   # No Correr Sem Doer ... Toca no link e começa hoje.
]


def vt(q, a):
    """tempo do arquivo -> tempo do vídeo (v)."""
    for qq, ca, cb, d in CLIPS:
        if qq == q and ca - 0.05 <= a <= cb + 0.05: return a + d
    raise KeyError((q, a))


# marcas (tempo do arquivo de cada voz)
_M = {
    'junho': ('nar', 0.0), 'bando': ('nar', 2.63), 'mossoro': ('nar', 3.33), 'correndo': ('nar', 5.16),
    'oxe': ('lam', 0.06), 'botou': ('lam', 0.65), 'mas': ('lam', 3.35), 'sol_quente': ('lam', 5.06), 'lam1_fim': ('lam', 6.50),
    'meiodia': ('son', 0.0), 'rapaz_s': ('son', 0.85), 'sol_massa': ('son', 1.85), 'son1_fim': ('son', 3.20),
    'rapaz_l': ('lam', 8.38), 'nem_eu': ('lam', 9.04), 'coragem': ('lam', 10.21), 'lam2_fim': ('lam', 12.23),
    'asfalto': ('joe', 0.09), 'paga': ('joe', 2.06), 'joe1_fim': ('joe', 3.61),
    'corri': ('cor', 0.18), 'cafe': ('cor', 1.95), 'maxima': ('cor', 3.02), 'graus': ('cor', 4.36), 'setembro': ('cor', 5.82),
    'inverno': ('cor', 6.94), 'cedinho': ('cor', 9.13), 'tarde': ('cor', 10.10), 'cor1_fim': ('cor', 10.95),
    'promocao': ('son', 3.63), 'son2_fim': ('son', 4.64),
    'roupa': ('cor', 11.35), 'bone': ('cor', 12.82), 'protetor': ('cor', 13.30), 'cor2_fim': ('cor', 13.95),
    'sede': ('son', 5.00), 'son3_fim': ('son', 6.47),
    'atrasou': ('cor', 14.36), 'bebe': ('cor', 15.88), 'antes': ('cor', 16.30), 'durante': ('cor', 16.85), 'depois': ('cor', 17.72),
    'nocalor': ('cor', 18.35), 'diminui': ('cor', 19.05), 'passo': ('cor', 20.12), 'cor3_fim': ('cor', 22.09),
    'ese': ('joe', 4.06), 'tontura': ('joe', 4.93), 'enjoo': ('joe', 5.65), 'cabeca': ('joe', 6.25), 'caibra': ('joe', 7.35), 'joe2_fim': ('joe', 7.77),
    'para': ('cor', 22.42), 'sombra': ('cor', 23.33), 'agua': ('cor', 23.96), 'melhorar': ('cor', 24.75), 'procura': ('cor', 25.64),
    'confusao': ('cor', 26.97), 'emergencia': ('cor', 28.20), 'liga': ('cor', 29.42), 'cor4_fim': ('cor', 30.48),
    'lampiao_s': ('son', 6.85), 'eu_agora': ('son', 8.63), 'son4_fim': ('son', 9.92),
    'nocsd': ('nar', 6.80), 'escolhe': ('nar', 7.94), 'tres': ('nar', 8.70), 'joelho_n': ('nar', 9.65), 'corre_cam': ('nar', 10.80),
    'conversa': ('nar', 11.87), 'link': ('nar', 13.42), 'comeca': ('nar', 14.18), 'nar_fim': ('nar', 15.10),
}
M = {k: round(vt(q, a), 3) for k, (q, a) in _M.items()}
FIM = 76.8
SR = 44100


def le(p, filt=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', p]
    if filt: cmd += ['-af', filt]
    raw = subprocess.run(cmd + ['-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, '<i2').astype(float) / 32768


def faixas(OFF, N, filt=None, ganho=None):
    tr = {q: np.zeros(N) for q in ARQ}
    cache = {}
    for q, a, b, d in CLIPS:
        if q not in cache: cache[q] = le(VZ + ARQ[q], filt)
        x = cache[q][int(a * SR):int(b * SR)].copy() * (ganho or {}).get(q, 1.0)
        f = int(0.015 * SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
        i0 = int((a + d + OFF) * SR)
        j = min(N, i0 + len(x)); tr[q][i0:j] += x[:j - i0]
    return tr


if __name__ == '__main__':
    OFF = 0.25
    N = int((OFF + FIM + 0.4) * SR)
    tr = faixas(OFF, N)
    env = {}
    hop = SR // 30
    for q, x in tr.items():
        n = N // hop
        r = np.sqrt(np.convolve(x ** 2, np.ones(int(0.05 * SR)) / int(0.05 * SR), 'same'))[:n * hop:hop]
        mx = np.percentile(r[r > 1e-4], 95) if (r > 1e-4).any() else 1
        env[q] = [round(float(min(1, v / mx)), 3) for v in r]
    json.dump(dict(env=env, fim=FIM), open(AUD + 'tl.json', 'w'))
    for k, v in sorted(M.items(), key=lambda x: x[1]): print(f'{v:7.2f} {k}')
    # sobreposições
    ivs = sorted((a + d, b + d, q) for q, a, b, d in CLIPS)
    for (a1, b1, q1), (a2, b2, q2) in zip(ivs, ivs[1:]):
        print(f'{q1}->{q2} gap {a2 - b1:+.2f}')
