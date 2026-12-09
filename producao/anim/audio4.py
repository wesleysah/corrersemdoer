"""Áudio v3: fala do modo bolso (tela escurece sozinha), técnica com pisada + passada, 2 finais."""
import subprocess, numpy as np
from audio2 import *
import audio3
D1, D2, CORTE = 6.0, 13.6, 0.9
D = D1 + D2
P0 = 47.0 + D - CORTE; F0 = 46.3 + D
le, sil, seg = audio3.le, audio3.sil, audio3.seg
def mapa(t):            # tempo do vídeo original -> tempo novo
    return t if t < 16.1 else (t + D1 if t < 33.5 else t + D)

voz = le('/home/claude/vozes/voz_B.mp3')
g = lambda a, db: a * 10 ** (db / 20)
bol = g(le('voz3/bolso.mp3'), 0.5)[:int(5.6 * SR)]
pis = g(le('voz3/pisada.mp3'), 0.6)[:int(4.1 * SR)]
pas = g(le('voz3/passada.mp3'), 0.6)
cta = g(le('voz3/cta.mp3'), 0.4)
lev = g(le('voz3/leve.mp3'), 0.6)[:int(2.5 * SR)]
viu = g(le('voz3/viu.mp3'), 0.6)[:int(1.1 * SR)]
tecv = np.zeros(int(D2 * SR))
for t0, a in ((0.3, pis), (4.75, lev), (8.0, pas), (11.9, viu)):   # falas na cena da técnica
    i = int(t0 * SR); n = min(len(a), len(tecv) - i); tecv[i:i + n] += a[:n]
bolv = np.concatenate([sil(0.2), bol]); bolv = np.pad(bolv, (0, int(D1 * SR) - len(bolv)))
ini = np.concatenate([seg(voz, 0, 16.1), bolv, seg(voz, 16.1, 33.5), tecv, seg(voz, 33.5, 46.3)])

def eventos4(com_preco):
    E = []
    E += [(0.0, whoosh(0.7, 200, 2500, 0.45)), (0.55, impact(0.35)), (0.25, pop(620, 0.4)), (0.4, bell(1568, 0.12))]
    E += [(k + 0.02, tick()) for k in range(1, 7)]
    for t in (6.75, 9.65, 13.45, 16.05, 23.55, 28.35, 33.45):
        E.append((mapa(t) if t != 16.05 else 16.05 + D1, whoosh(0.42, 350, 4200, 0.42)))
    E += [(6.8, pop(300, 0.3, 0.25))]
    E += [(k + 0.02, tick()) for k in (10.7, 11.7, 12.7)]
    E += [(12.85, beep(880)), (13.02, beep(1175))]
    E += [(16.0, riser(0.9, 0.12)), (16.9, pop(160, 0.25, 0.35))]                    # tela escurece sozinha
    E += [(mapa(17.0) + 0.8 * k, bell(1046 * 2 ** (k / 12 * 2), 0.10, 0.8)) for k in range(7)]
    E += [(mapa(t), click(0.5)) for t in (25.4, 26.25, 26.75)] + [(mapa(27.3), bell(988, 0.16)), (mapa(27.35), pop(520, 0.2))]
    E += [(mapa(29.0) + k + 0.02, tick(0.12)) for k in range(4)] + [(mapa(31.0), pop(600, 0.3))]
    T = 33.5 + D1                                                                       # cena da técnica
    E += [(T + 1.2, click(0.5)), (T + 1.45, pop(330, 0.3)), (T + 4.05, bell(1568, 0.2)), (T + 4.07, pop(760, 0.3))]
    E += [(T + 7.0, click(0.45)), (T + 7.6, click(0.5)), (T + 7.85, pop(330, 0.3)), (T + 10.4, bell(1568, 0.2)), (T + 10.42, pop(760, 0.3))]
    E += [(mapa(33.45 + 0.1), whoosh(0.8, 250, 5000, 0.5)), (mapa(34.2), pop(440, 0.25)), (mapa(36.65), whoosh(0.42, 350, 4200, 0.42))]
    E += [(mapa(33.85) + 0.07 * k, tick(0.10)) for k in range(18)]
    E += [(mapa(34.0) + 0.09 * k, pop(500 + 40 * k, 0.12)) for k in range(8)]
    E += [(mapa(37.75), riser(0.25, 0.2)), (mapa(37.95), shutter(0.7)), (mapa(37.97), bell(2637, 0.08, 0.5))]
    E += [(mapa(39.6), riser(1.2, 0.3)), (mapa(40.8), impact(0.7)), (mapa(41.05), pop(620, 0.45)), (mapa(41.1), bell(1568, 0.18))]
    if com_preco:
        P = P0; V = P + 0.3
        E += [(P - 0.05, whoosh(0.5, 300, 4000, 0.45)), (V, pop(620, 0.35)), (V + 1.95, pop(520, 0.35)),
              (V + 3.8, impact(0.55)), (V + 3.82, bell(1318, 0.3)), (V + 3.9, bell(1975, 0.18)),
              (V + 5.25, pop(700, 0.35)), (V + 6.2, pop(760, 0.3)), (V + 6.5, pop(800, 0.4))]
    else:
        E += [(F0 - 0.05, whoosh(0.5, 300, 4000, 0.45)), (F0 + 0.1, pop(620, 0.35)), (F0 + 0.55, pop(520, 0.3)),
              (F0 + 0.35, impact(0.45)), (F0 + 0.37, bell(1318, 0.25))]
    return E

audio3.eventos3 = eventos4
audio3.ini = ini; audio3.P0 = P0; audio3.F0 = F0
audio3.PRECO_V = np.concatenate([sil(0.13), g(le('voz3/preco37.mp3'), 0.5)]); audio3.PRECO_DUR = 9.2
if __name__ == '__main__':
    for com, n in ((True, 'preco'), (False, 'sem')):
        audio3.monta(com, f'out4/audio_{n}.m4a')
        subprocess.run(['ffmpeg','-v','error','-y','-i',f'out4/audio_{n}.m4a','-af','volume=2.9dB,alimiter=limit=0.9:level=false','-c:a','aac','-b:a','192k',f'out4/audio_{n}_f.m4a'], check=True)
