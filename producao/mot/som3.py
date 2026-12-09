"""Áudio do vídeo de Stories v3: narração nova das dicas (aud/dicas.mp3), começo sem os 2 primeiros gemidos."""
import sys, json, subprocess, wave, numpy as np
sys.path.insert(0, '/home/claude/anim')
src = open('/home/claude/mot/som.py').read()
src = src[:src.index("ev = []")]                     # só as funções de som
exec(src)
D = json.load(open('/home/claude/mot/dicas.json')); FIM = D['fim']; SP = D['SP']; SK = 2.6
O = 0.4; DUR = round(O + (FIM - SK) + 14.8, 2)
def U(u): return O + u - SK                         # relógio das dicas -> tempo do vídeo
def Vo(v):                                          # tempo antigo -> tempo do vídeo
    if v < 10.95: return U(v)
    return U(v - 27.05 + FIM)
F0n = Vo(29.95 - O)
def rtu(u):
    a, b, r0 = 3.2, 4.32, 6.88
    return min(u, a) + 0.45 * min(max(u - a, 0), b - a) + max(0, u - r0) + 2
ev = []; per = 0.28 * 1.2
def pisadas(u0, u1, som):
    u = u0; ant = rtu(u0) % per
    while u < u1:
        u += 1 / 600; ph = rtu(u) % per
        if ph < ant: ev.append((U(u), som()))
        ant = ph
T = D['tips']
pisadas(SK, 4.32, lambda: tum(0.75)); pisadas(6.88, 10.6, lambda: tum(0.4))
pisadas(T[2]['x'], T[2]['sw'], lambda: tum(0.8)); pisadas(T[2]['sw'], T[3]['s'] - 0.3, lambda: tick(0.12))
ev += [(U(4.32), scratch()), (U(4.32), impact(0.55)), (U(4.32), shutter(0.35)), (U(4.95), whoosh(0.6, 200, 1400, 0.3)), (U(6.7), whoosh(0.55, 1400, 300, 0.28))]
for i, x in enumerate([6.88, 7.28, 7.44, 7.72, 7.84]): ev.append((U(x), pop(560 + 70 * i, 0.22, 0.12)))
ev += [(U(10.45), whoosh(0.4, 600, 3000, 0.25)), (U(T[0]['s'] - 0.05), pop(700, 0.28))]
for i, p in enumerate(T):
    if i > 0: ev.append((U(p['s'] - 0.3), whoosh(0.45, 500, 4200, 0.38)))
    ev.append((U(p['x']), erro())); ev.append((U(p['sw'] - 0.02), boing(0.3))); ev.append((U(p['k']), bell(1568, 0.26, 1.1)))
ev += [(U(T[0]['x'] + 0.5), freio()), (U(T[1]['sw'] - 0.5), riser(0.5, 0.25))]
ev += [(Vo(27.0), whoosh(0.5, 2500, 400, 0.3)), (Vo(27.1), whoosh(2.3, 300, 900, 0.16)), (Vo(28.37), pop(820, 0.35)), (Vo(28.4), bell(1318, 0.24, 1.2)),
       (Vo(29.1), whoosh(0.5, 400, 4000, 0.4)), (Vo(29.35), pop(600, 0.25)), (Vo(29.5), pop(760, 0.25))]
ev += [(F0n + 0.1, whoosh(0.6, 300, 2500, 0.32)), (F0n + 2.55, whoosh(0.5, 2500, 300, 0.28))]
for i in range(3): ev.append((F0n + 2.75 + 0.08 * i, tick(0.2)))
ev += [(F0n + 5.35, whoosh(0.45, 1800, 400, 0.25)), (F0n + 5.6, pop(640, 0.3)), (F0n + 5.85, pop(820, 0.35)), (F0n + 5.9, bell(1568, 0.2, 1.2))]
ev += [(F0n + 4.6, impact(0.6)), (F0n + 4.6, click(0.45)), (F0n + 4.68, bell(1760, 0.22, 1.6))]
ev = [(t, x) for t, x in ev if t >= 0]
sfx = mix(DUR, ev)
voz = np.zeros(int(DUR * SR))
def put(x, t):
    i = int(t * SR); n = min(len(x), len(voz) - i); voz[i:i + n] += x[:n]
a = le('aud/voz.mp3')
intro = a[int(SK * SR):int(10.7 * SR)].copy(); intro[-int(.03 * SR):] *= np.linspace(1, 0, int(.03 * SR))
put(intro, U(SK))
fim_a = a[int(27.0 * SR):int(29.26 * SR)].copy(); fim_a[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR)); put(fim_a, Vo(27.0))
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'aud/dicas.mp3', '-af', f'atempo={SP}', '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
dz = np.frombuffer(raw, '<i2').astype(float) / 32768
for i, u in D['place']:
    s0, s1 = D['seg'][i]; seg = dz[max(0, int((s0 / SP - 0.03) * SR)):int((s1 / SP + 0.04) * SR)].copy()
    r = int(.015 * SR); seg[:r] *= np.linspace(0, 1, r); seg[-r:] *= np.linspace(1, 0, r)
    put(seg, U(u) - 0.03)
put(le('aud/fim.mp3'), F0n)
m = np.zeros(int(DUR * SR)); ms = U(10.6); mm = musica(DUR - ms); m[int(ms * SR):int(ms * SR) + len(mm)] = mm
envv = np.convolve(np.abs(voz), np.ones(int(.12 * SR)) / int(.12 * SR), 'same')
duck = 1 - 0.55 * np.clip(envv / (envv.max() * .25), 0, 1)
s = voz * 1.0 + sfx * 0.6 + m * 0.16 * duck
s /= np.abs(s).max() * 1.05
nf = int(0.8 * SR); s[-nf:] *= np.linspace(1, 0, nf) ** 1.5      # fecha suave
w = wave.open('aud/mix3.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((s * 32767).astype('<i2').tobytes()); w.close(); print('ok', DUR, len(ev))
