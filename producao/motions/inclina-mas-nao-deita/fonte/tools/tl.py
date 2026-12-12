"""Linha do tempo das falas: cada trecho de arquivo (a..b, tempo do arquivo) entra no vídeo com um deslocamento.
v = tempo do vídeo (sem o OFF). Gera a faixa de voz de cada personagem e o envelope da boca (30 por segundo)."""
import os, json, subprocess, numpy as np
AUD = '/mnt/project-files/correr-sem-doer/motion/inclina-mas-nao-deita/fonte/audio/'
ARQ = {'sonh': 'sonhador.mp3', 'corr': 'corredor.mp3', 'joel': 'joelho.mp3', 'narr': 'narrador.mp3'}
# (quem, a, b, inicio_da_fala_no_arquivo, v_da_fala)   tempos do arquivo medidos com silencedetect
CLIPS = [
    ('sonh', 0.00, 4.40, 0.08, 0.38),     # 0 Vi num vídeo que viralizou: pra correr fácil, é só inclinar o corpo!
    ('corr', 0.00, 3.55, 0.00, 5.35),     # 1 [risada] Ô, tá correndo ou tá cheirando o asfalto?
    ('corr', 4.50, 6.50, 4.72, 9.45),     # 2 Agora virou poste de luz.
    ('joel', 0.00, 4.60, 0.00, 11.55),    # 3 [suspiro] Dessa vez eu nem tô na história. Que alívio.
    ('corr', 6.55, 16.10, 6.64, 16.75),   # 4 O segredo é pouquinho...
    ('corr', 16.25, 26.15, 16.32, 26.80), # 5 Faz o teste...
    ('sonh', 4.45, 6.27, 4.64, 37.30),    # 6 Ué... ficou leve!
    ('corr', 26.55, 29.20, 26.72, 39.00), # 7 Pouquinho. Mais que isso é mergulho.
    ('narr', 0.00, 8.40, 0.32, 42.10),    # 8 CTA
]


def off(i):
    q, a, b, fa, fv = CLIPS[i]
    return fv - fa


def V(i, ft):
    return ft + off(i)


M = dict(
    vi=V(0, 0.08), viral=V(0, 0.85), pra_correr=V(0, 1.63), inclinar=V(0, 2.95), sonh1_fim=V(0, 4.20),
    risada=V(1, 0.0), o_ta=V(1, 1.39), cheirando=V(1, 2.25), corr1_fim=V(1, 3.32),
    agora=V(2, 4.72), poste=V(2, 5.55), corr2_fim=V(2, 6.21),
    suspiro=V(3, 0.0), dessa=V(3, 0.84), historia=V(3, 2.19), alivio=V(3, 3.62), joel_fim=V(3, 4.45),
    segredo=V(4, 6.64), pouquinho1=V(4, 7.20), tornozelo=V(4, 8.15), cintura=V(4, 9.54), inteiro=V(4, 10.78), tabua=V(4, 11.54),
    demais=V(4, 13.66), corr3_fim=V(4, 15.91),
    teste=V(5, 16.34), em_pe=V(5, 17.31), caindo=V(5, 17.98), caindo_fim=V(5, 20.53), quando=V(5, 20.94), sai=V(5, 21.50),
    essa=V(5, 22.81), essa_fim=V(5, 23.88), olha=V(5, 24.28), nao_pe=V(5, 25.41), corr4_fim=V(5, 26.01),
    ue=V(6, 4.64), leve=V(6, 5.14), leve_fim=V(6, 5.92),
    pouquinho2=V(7, 26.72), mais=V(7, 27.57), mergulho=V(7, 28.45), corr5_fim=V(7, 29.07),
    essa_e=V(8, 0.32), app=V(8, 2.60), correr_sd=V(8, 2.80), junto=V(8, 3.88), plano=V(8, 4.60), cinco=V(8, 5.44),
    comeca=V(8, 6.44), hoje=V(8, 6.80), ritmo=V(8, 7.88), fim=V(8, 8.22),
)
FIM_VOZ = M['fim']

SR = 44100


def le(p, filt=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', p]
    if filt: cmd += ['-af', filt]
    raw = subprocess.run(cmd + ['-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, '<i2').astype(float) / 32768


def faixas(OFF, N, filt=None):
    """uma faixa por personagem (np arrays de N amostras), já no lugar."""
    tr = {q: np.zeros(N) for q in ARQ}
    cache = {}
    for i, (q, a, b, fa, fv) in enumerate(CLIPS):
        p = AUD + ARQ[q]
        if not os.path.exists(p): continue
        if q not in cache: cache[q] = le(p, filt)
        x = cache[q][int(a * SR):int(b * SR)].copy()
        f = int(0.015 * SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
        i0 = int((a + off(i) + OFF) * SR)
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
    json.dump(dict(M=M, env=env), open('/home/user/inc/aud/tl.json', 'w'))
    print({k: round(v, 2) for k, v in M.items()})
