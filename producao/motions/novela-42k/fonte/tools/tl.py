"""Linha do tempo das falas: cada trecho de arquivo (a..b, tempo do arquivo) entra no vídeo com um deslocamento.
v = tempo do vídeo (sem o OFF). Gera a faixa de voz de cada personagem e o envelope da boca (30 por segundo)."""
import os, json, subprocess, numpy as np
AUD = '/home/user/n42/aud/'
ARQ = {'mara': '1-maratonista.mp3', 'sonh': '2-sonhador.mp3', 'corr': '3-corredor.mp3', 'joel': '4-joelho.mp3', 'narr': '5-narrador-app.mp3'}
# (quem, a, b, inicio_da_fala_no_arquivo, v_da_fala)
CLIPS = [
    ('mara', 0.00, 8.00, 0.08, 0.35),
    ('sonh', 0.00, 4.60, 0.13, 8.20),
    ('sonh', 4.60, 10.30, 5.21, 13.10),
    ('joel', 0.00, 5.12, 0.00, 19.50),
    ('corr', 0.00, 4.60, 0.07, 25.00),
    ('sonh', 10.30, 13.90, 10.64, 29.60),
    ('narr', 0.00, 7.60, 0.08, 33.30),
    ('corr', 4.60, 7.70, 5.34, 40.90),
    ('sonh', 13.90, 16.30, 14.11, 43.70),
    ('narr', 7.60, 11.00, 8.40, 46.60),
    ('sonh', 16.30, 18.60, 16.50, 50.00),
    ('mara', 8.00, 13.84, 8.51, 52.60),
    ('narr', 11.00, 16.08, 11.52, 58.50),
    ('sonh', 18.60, 21.52, 18.96, 63.60),
]


def off(i):
    q, a, b, fa, fv = CLIPS[i]
    return fv - fa


def V(i, ft):
    """tempo do arquivo -> tempo do vídeo, para o trecho i."""
    return ft + off(i)


# marcas (tempo do arquivo, pausas medidas com silencedetect e tempos das palavras do ElevenLabs)
M = dict(
    trinta=V(0, 0.08), maximo=V(0, 1.77), vinte8=V(0, 3.16), km28=V(0, 3.84), quero=V(0, 5.02), q42=V(0, 6.40), mara1_fim=V(0, 7.39),
    eu_so=V(1, 0.13), uma=V(1, 0.95), correr5=V(1, 1.86), cinco_km=V(1, 2.32), sem_parar1=V(1, 3.50), sonh1_fim=V(1, 4.15),
    comprei=V(2, 5.21), dez=V(2, 6.56), vitamina=V(2, 7.36), whey=V(2, 8.16), agora=V(2, 8.80), compra_fim=V(2, 10.00),
    gemido=V(3, 0.0), ei=V(3, 1.11), comprou=V(3, 1.82), pra_mim=V(3, 3.58), joel_fim=V(3, 4.83),
    tenis_se=V(4, 0.07), joelho_nao=V(4, 1.39), devagar=V(4, 2.74), corr1_fim=V(4, 3.75),
    sem_rel=V(5, 10.64), sem_dez=V(5, 11.63), so_cel=V(5, 12.84), cel_fim=V(5, 13.67),
    corre=V(6, 0.08), caminha=V(6, 1.21), sem_pressa=V(6, 2.03), se_corpo=V(6, 3.10), plano_muda=V(6, 4.37), tudo_certo=V(6, 5.45), segue=V(6, 6.43), app_fim=V(6, 6.82),
    e_ai=V(7, 5.34), corr2_fim=V(7, 7.53),
    risada=V(8, 14.11), calcar=V(8, 15.00), calcar_fim=V(8, 16.04),
    catorze=V(9, 8.40), catorze_fim=V(9, 10.44),
    cinco_k=V(10, 16.50), sem_parar2=V(10, 17.40), cincok_fim=V(10, 18.28),
    cinco_pra=V(11, 8.51), q42_pra=V(11, 9.89), cada=V(11, 11.46), mara2_fim=V(11, 13.64),
    qual=V(12, 11.52), comeca=V(12, 13.29), com_o=V(12, 14.76), cta_fim=V(12, 15.93),
    alguem=V(13, 18.96), um_tenis=V(13, 19.64), quase=V(13, 20.47), fim=V(13, 21.34),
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
    # sem o arquivo do Corredor: boca abre e fecha nos tempos estimados das falas
    if not os.path.exists(AUD + ARQ['corr']):
        n = N // hop
        e = [0.0] * n
        for i, (q, a, b, fa, fv) in enumerate(CLIPS):
            if q != 'corr': continue
            fim = {4: 3.88, 7: 7.68}[i] + off(i)
            for k in range(int((fv + OFF) * 30), min(n, int((fim + OFF) * 30))):
                e[k] = round(0.5 + 0.45 * abs(np.sin(k * 0.9)), 3)
        env['corr'] = e
    json.dump(dict(M=M, env=env), open('/home/user/n42/aud/tl.json', 'w'))
    print({k: round(v, 2) for k, v in M.items()})
