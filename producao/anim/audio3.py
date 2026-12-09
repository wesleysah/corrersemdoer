"""Áudio do vídeo atualizado: narração com a frase da pisada, pausa do preço encurtada, versão sem preço com CTA."""
import sys, subprocess, numpy as np
from audio2 import *
D = 4.4; CORTE = 0.9
P0 = 47.0 + D - CORTE; F0 = 46.3 + D

def le(arq):
    v = subprocess.run(['ffmpeg','-v','error','-i',arq,'-f','s16le','-ac','1','-ar',str(SR),'-'], capture_output=True).stdout
    return np.frombuffer(v, np.int16).astype(np.float64) / 32768
def sil(s): return np.zeros(int(round(s * SR)))
def seg(x, a, b): return x[int(round(a * SR)):int(round(b * SR))]

voz = le('/home/claude/vozes/voz_B.mp3')
pis = le('voz3/pisada.mp3') * 10 ** (0.6 / 20); pis = pis[:int(4.1 * SR)]
cta = le('voz3/cta.mp3') * 10 ** (0.4 / 20)
ini = np.concatenate([seg(voz, 0, 33.5), sil(0.3), pis, sil(D - 0.3 - len(pis) / SR), seg(voz, 33.5, 46.3)])

def eventos3(com_preco):
    E = []
    E += [(0.0, whoosh(0.7, 200, 2500, 0.45)), (0.55, impact(0.35)), (0.25, pop(620, 0.4)), (0.4, bell(1568, 0.12))]
    E += [(k + 0.02, tick()) for k in range(1, 7)]
    for t in (6.75, 9.65, 13.45, 16.05, 23.55, 28.35, 33.45):
        E.append((t, whoosh(0.42, 350, 4200, 0.42)))
    E += [(6.8, pop(300, 0.3, 0.25))]
    E += [(k + 0.02, tick()) for k in (10.7, 11.7, 12.7)]
    E += [(12.85, beep(880)), (13.02, beep(1175))]
    E += [(14.4, click(0.55)), (14.48, pop(180, 0.35, 0.3))]                         # escurecer tela
    E += [(17.0 + 0.8 * k, bell(1046 * 2 ** (k / 12 * 2), 0.10, 0.8)) for k in range(7)]
    E += [(t, click(0.5)) for t in (25.4, 26.25, 26.75)] + [(27.3, bell(988, 0.16)), (27.35, pop(520, 0.2))]
    E += [(29.0 + k + 0.02, tick(0.12)) for k in range(4)] + [(31.0, pop(600, 0.3))]  # exercício
    E += [(34.7, click(0.5)), (34.95, pop(330, 0.3)), (36.6, bell(1568, 0.2)), (36.62, pop(760, 0.3))]  # técnica: toque, errado, certo
    d = D
    E += [(33.45 + d, whoosh(0.8, 250, 5000, 0.5)), (34.2 + d, pop(440, 0.25)), (36.65 + d, whoosh(0.42, 350, 4200, 0.42))]
    E += [(33.85 + d + 0.07 * k, tick(0.10)) for k in range(18)]
    E += [(34.0 + d + 0.09 * k, pop(500 + 40 * k, 0.12)) for k in range(8)]
    E += [(37.75 + d, riser(0.25, 0.2)), (37.95 + d, shutter(0.7)), (37.97 + d, bell(2637, 0.08, 0.5))]
    E += [(39.6 + d, riser(1.2, 0.3)), (40.8 + d, impact(0.7)), (41.05 + d, pop(620, 0.45)), (41.1 + d, bell(1568, 0.18))]
    if com_preco:
        P = P0; V = P + 0.3
        E += [(P - 0.05, whoosh(0.5, 300, 4000, 0.45)), (V, pop(620, 0.35)), (V + 1.95, pop(520, 0.35)),
              (V + 3.25, impact(0.55)), (V + 3.27, bell(1318, 0.3)), (V + 3.35, bell(1975, 0.18)),
              (V + 4.9, pop(700, 0.35)), (V + 6.0, pop(800, 0.4))]
    else:
        E += [(F0 - 0.05, whoosh(0.5, 300, 4000, 0.45)), (F0 + 0.1, pop(620, 0.35)), (F0 + 0.55, pop(520, 0.3)),
              (F0 + 0.35, impact(0.45)), (F0 + 0.37, bell(1318, 0.25))]
    return E

def monta(com, out):
    if com:
        pv = globals().get('PRECO_V')
        v = np.concatenate([ini, seg(voz, 47.2, len(voz) / SR) if pv is None else pv]); dur = P0 + globals().get('PRECO_DUR', 8.6)
    else:
        v = np.concatenate([ini, sil(0.25), cta]); dur = F0 + globals().get('FIM_DUR', 4.0)
    v = np.pad(v, (0, max(0, int(dur * SR) - len(v))))[:int(dur * SR)]
    sfx = mix(dur, eventos3(com)); mus = musica(dur)
    e = np.convolve(np.abs(v), np.ones(2205) / 2205, 'same')
    duck = np.clip(e / 0.02, 0, 1); duck = np.convolve(duck, np.ones(8820) / 8820, 'same')
    mus = mus * (0.55 - 0.33 * duck)
    fadeo = np.ones(len(mus)); nf = int(1.2 * SR); fadeo[-nf:] = np.linspace(1, 0, nf)
    bed = np.tanh((mus * 0.5 + sfx * 0.55) * 1.1) / 1.1 * fadeo
    mixf = bed + v * 1.0
    mixf = np.tanh(mixf * 1.05) / 1.05
    st = np.stack([mixf, mixf], 1)
    (np.clip(st, -1, 1) * 32767).astype(np.int16).tofile(out + '.raw')
    subprocess.run(['ffmpeg','-v','error','-y','-f','s16le','-ar',str(SR),'-ac','2','-i',out + '.raw','-c:a','aac','-b:a','192k',out], check=True)
    print(out, dur)

if __name__ == '__main__':
    monta(True, 'out3/audio_preco.m4a'); monta(False, 'out3/audio_sem.m4a')
