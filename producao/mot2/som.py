import numpy as np, subprocess, json, wave
from musica import calma
SR = 44100
T = json.load(open('tempo.json')); DUR = T['dur']; N = int(DUR * SR)
def le(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, '<i2').astype(float) / 32768
def put(buf, x, t, g=1.0):
    i = int(t * SR)
    if i < 0: x = x[-i:]; i = 0
    j = min(N, i + len(x)); buf[i:j] += x[:j - i] * g

voz = np.zeros(N); put(voz, le('aud/voz_pausada.wav'), 0); put(voz, le('aud/fim2.mp3'), T['app']); put(voz, le('aud/fecho.mp3'), T['fecho'])
erro, certo, wh, pop, selo = (le(f'aud/{k}.mp3') for k in ('erro', 'certo', 'whoosh', 'pop', 'selo'))
sfx = np.zeros(N)
put(sfx, pop, T['intro'][0] - 0.1, 1.6)
for d in T['dicas']:
    put(sfx, wh, d['nome'] - 0.85 - 0.12, 1.5)
    put(sfx, erro, d['errado'] - 0.55, 0.5)
    put(sfx, certo, d['certo'] - 0.55, 0.45)
put(sfx, wh, T['app'] - 0.75, 1.5); put(sfx, wh, T['app'] - 0.35, 1.0)
put(sfx, selo, T['bonus_palavra'] - 0.12 - 0.26, 0.55)
put(sfx, wh, T['fecho'] - 0.65, 1.5)
put(sfx, pop, T['semdor'] - 0.08, 1.2); put(sfx, pop, T['toca'] - 0.12, 1.5)

m = calma(DUR)
env = np.convolve(np.abs(voz), np.ones(int(.15 * SR)) / int(.15 * SR), 'same')
duck = 1 - 0.5 * np.clip(env / (env.max() * .2), 0, 1)
s = voz + sfx * 0.8 + m * 0.11 * duck
s /= np.abs(s).max() * 1.05
w = wave.open('aud/mix.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((s * 32767).astype('<i2').tobytes()); w.close(); print('ok')
