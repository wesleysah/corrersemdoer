"""Áudio da versão de menos de 60 s: sem Evolução/Stories, técnica só com a pisada."""
import subprocess, numpy as np
from audio2 import *
import audio3, audio4
from audio4 import le, sil, seg, g, voz, bolv, pis, lev
D1, D2 = 6.0, 7.4
T = 33.5 + D1
C10 = 33.5 + D1 + D2                  # início da tela Hoje final
P0 = C10 + 5.33; F0 = C10 + 5.5
def mapa(t):
    if t < 16.1: return t
    if t < 33.5: return t + D1
    if t >= 40.8: return t - 40.8 + C10
    return None
tecv = np.zeros(int(D2 * SR))
for t0, a in ((0.3, pis), (4.75, lev)):
    i = int(t0 * SR); n = min(len(a), len(tecv) - i); tecv[i:i + n] += a[:n]
ini = np.concatenate([seg(voz, 0, 16.1), bolv, seg(voz, 16.1, 33.5), tecv, seg(voz, 40.8, 46.3)])

def eventos5(com_preco):
    E = []
    E += [(0.0, whoosh(0.7, 200, 2500, 0.45)), (0.55, impact(0.35)), (0.25, pop(620, 0.4)), (0.4, bell(1568, 0.12))]
    E += [(k + 0.02, tick()) for k in range(1, 7)]
    for t in (6.75, 9.65, 13.45, 23.55, 28.35):
        E.append((mapa(t), whoosh(0.42, 350, 4200, 0.42)))
    E += [(16.05 + D1, whoosh(0.42, 350, 4200, 0.42)), (T - 0.05, whoosh(0.8, 250, 5000, 0.5)), (C10 - 1.2, riser(1.2, 0.3)), (C10, impact(0.7)), (C10 + 0.25, pop(620, 0.45)), (C10 + 0.3, bell(1568, 0.18))]
    E += [(6.8, pop(300, 0.3, 0.25))]
    E += [(k + 0.02, tick()) for k in (10.7, 11.7, 12.7)]
    E += [(12.85, beep(880)), (13.02, beep(1175))]
    E += [(16.0, riser(0.9, 0.12)), (16.9, pop(160, 0.25, 0.35))]
    E += [(mapa(17.0) + 0.8 * k, bell(1046 * 2 ** (k / 12 * 2), 0.10, 0.8)) for k in range(7)]
    E += [(mapa(t), click(0.5)) for t in (25.4, 26.25, 26.75)] + [(mapa(27.3), bell(988, 0.16)), (mapa(27.35), pop(520, 0.2))]
    E += [(mapa(29.0) + k + 0.02, tick(0.12)) for k in range(4)] + [(mapa(31.0), pop(600, 0.3))]
    E += [(T + 1.2, click(0.5)), (T + 1.45, pop(330, 0.3)), (T + 4.05, bell(1568, 0.2)), (T + 4.07, pop(760, 0.3))]
    if com_preco:
        P = P0; V = P + 0.3
        E += [(P - 0.05, whoosh(0.5, 300, 4000, 0.45)), (V, pop(620, 0.35)), (V + 1.95, pop(520, 0.35)),
              (V + 3.8, impact(0.55)), (V + 3.82, bell(1318, 0.3)), (V + 3.9, bell(1975, 0.18)),
              (V + 5.25, pop(700, 0.35)), (V + 6.2, pop(760, 0.3)), (V + 6.5, pop(800, 0.4))]
    else:
        E += [(F0 - 0.05, whoosh(0.5, 300, 4000, 0.45)), (F0 + 0.1, pop(620, 0.35)), (F0 + 0.55, pop(520, 0.3)),
              (F0 + 0.35, impact(0.45)), (F0 + 0.37, bell(1318, 0.25))]
    return E

audio3.eventos3 = eventos5
audio3.ini = ini; audio3.P0 = P0; audio3.F0 = F0
audio3.PRECO_V = np.concatenate([sil(0.13), g(le('voz3/preco37.mp3'), 0.5)]); audio3.PRECO_DUR = 8.3; audio3.FIM_DUR = 3.6
if __name__ == '__main__':
    import os
    src = open('audio3.py').read()
    for com, n in ((True, 'preco'), (False, 'sem')):
        audio3.monta(com, f'out5/audio_{n}.m4a')
        subprocess.run(['ffmpeg','-v','error','-y','-i',f'out5/audio_{n}.m4a','-af','volume=2.9dB,alimiter=limit=0.9:level=false','-c:a','aac','-b:a','192k',f'out5/audio_{n}_f.m4a'], check=True)
