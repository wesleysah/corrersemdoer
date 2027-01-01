"""Tira a cauda de sala da voz (supressão de reverberação tardia, Lebart) e aperta o fim das sílabas."""
import sys, subprocess, numpy as np
SR = 44100
def le(p):
    r = subprocess.run(['ffmpeg','-v','error','-i',p,'-f','s16le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
    return np.frombuffer(r,'<i2').astype(float)/32768
def dereverb(x, t60=0.45, atraso=0.05, piso=0.16, forca=1.25):
    n, h = 2048, 512
    w = np.hanning(n)
    pad = np.concatenate([np.zeros(n), x, np.zeros(n)])
    fr = (len(pad) - n) // h
    S = np.stack([np.fft.rfft(pad[i*h:i*h+n]*w) for i in range(fr)])
    P = np.abs(S)**2
    D = int(atraso*SR/h)
    delta = 3*np.log(10)/t60
    a = np.exp(-2*delta*atraso)
    # potência suavizada no tempo para a estimativa da cauda
    Ps = P.copy()
    for i in range(1, fr): Ps[i] = 0.6*Ps[i-1] + 0.4*P[i]
    R = np.zeros_like(P); R[D:] = a*Ps[:-D]
    G = np.clip(1 - forca*R/(P+1e-12), piso, 1)
    # suaviza o ganho no tempo para não chiar
    for i in range(1, fr): G[i] = np.maximum(G[i], 0.5*G[i-1]) if False else 0.7*G[i] + 0.3*G[i-1]
    Y = S*G
    y = np.zeros(len(pad)); ws = np.zeros(len(pad))
    for i in range(fr):
        y[i*h:i*h+n] += np.fft.irfft(Y[i])*w; ws[i*h:i*h+n] += w**2
    y = y/np.maximum(ws, 1e-6)
    return y[n:n+len(x)]
x = le(sys.argv[1]); y = dereverb(x)
y = y/np.abs(y).max()*np.abs(x).max()
import wave
wv = wave.open(sys.argv[2],'wb'); wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR)
wv.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes()); wv.close()
