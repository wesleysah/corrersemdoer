"""Recorta a narração nas pausas e remonta com respiros entre as dicas. Gera aud/voz_pausada.wav e tempo.json."""
import numpy as np, subprocess, json, wave
SR = 44100
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'aud/voz.mp3', '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
x = np.frombuffer(raw, '<i2').astype(float) / 32768
# trechos de fala (início, fim) achados pelo silencedetect, na ordem do roteiro
S = [(0.0, .355), (.73, 1.773), (2.133, 3.296), (3.736, 5.138), (5.653, 6.283), (6.662, 8.35), (8.542, 10.036),
     (10.468, 11.678), (11.941, 12.602), (12.824, 13.688), (14.028, 14.601), (14.885, 16.448), (16.726, 18.387),
     (18.587, 19.514), (19.863, 20.416), (20.634, 23.423), (23.699, 24.321), (24.614, 25.382), (25.588, 26.48),
     (26.685, 27.357), (27.563, 29.729), (30.026, 31.992), (32.188, 34.004), (34.231, 35.333), (35.606, 37.592),
     (37.849, 40.61), (40.896, 41.696), (41.961, 42.995), (43.286, 44.25), (44.471, 45.47), (45.683, 46.618),
     (46.853, 49.086), (49.349, 49.668), (49.965, 51.8)]
assert len(S) == 34
PAD = 0.06
out = []          # (novo_inicio, idx)
def bloco(idxs, t0):
    """coloca os trechos idxs mantendo os espaços originais entre eles, a partir de t0; devolve (inicio, fim)"""
    base = S[idxs[0]][0]
    for i in idxs: out.append((t0 + S[i][0] - base, i))
    return t0, t0 + S[idxs[-1]][1] - base

T = {}
cur = 0.6
T['intro'] = [cur + S[i][0] for i in range(4)]
_, fim = bloco([0, 1, 2, 3], cur)
cur = fim + 1.4
dicas = [(4, [5, 6], [7, 8, 9]), (10, [11], [12, 13]), (14, [15], [16, 17, 18]),
         (19, [20], [21, 22]), (23, [24], [25]), (26, [27, 28], [29, 30])]
T['dicas'] = []
for nome, errado, certo in dicas:
    n0, n1 = bloco([nome], cur)
    e0, e1 = bloco(errado, n1 + 0.8)
    e1 = max(e1, e0 + 3.0)                         # errado na tela pelo menos 3 s
    c0, c1 = bloco(certo, e1 + 1.0)
    c1 = max(c1, c0 + 3.4)                         # certo na tela pelo menos 3,4 s
    T['dicas'].append({'nome': n0, 'errado': e0, 'errado_fim': e1, 'certo': c0, 'fim': c1})
    cur = c1 + 1.25
A0 = cur + 0.2
T['app'] = A0; T['olha'] = A0; T['bonus'] = A0 + 1.56; T['bonus_palavra'] = A0 + 2.0; T['fim_voz'] = A0 + 9.36
f = T['fim_voz'] + 1.0
T['fecho'] = f; T['zero'] = f + 1.49; T['semdor'] = f + 2.88; T['toca'] = f + 3.89; T['fecho_fim'] = f + 5.88
T['dur'] = round(f + 5.88 + 2.6, 2)
y = np.zeros(int(T['dur'] * SR))
for t, i in out:
    a, b = S[i]; seg = x[max(0, int((a - PAD) * SR)):int((b + PAD) * SR)].copy()
    r = int(.02 * SR); seg[:r] *= np.linspace(0, 1, r); seg[-r:] *= np.linspace(1, 0, r)
    if i == 0: seg *= 0.35                         # gemido do início mais baixo
    j = int((t - PAD) * SR); y[j:j + len(seg)] += seg
w = wave.open('aud/voz_pausada.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(y, -1, 1) * 32767).astype('<i2').tobytes()); w.close()
json.dump(T, open('tempo.json', 'w'), indent=1)
print(json.dumps(T, indent=1))
