import sys; sys.path.insert(0,'/home/claude/anim')
import numpy as np, subprocess
from audio2 import *
D=16.0
def erro(vol=0.3):
    n=int(.22*SR); t=np.arange(n)/SR
    x=(np.sign(np.sin(2*np.pi*180*t))*0.5+np.sin(2*np.pi*140*t))*env(n,.003,.07)
    return x*vol
ev=[]
for k in range(3): ev.append((0.15+0.12*k, pop(600+120*k,0.3)))
ev.append((0.55, whoosh(0.6,250,2500,0.35)))
for i in range(6):
    tc=1.6+2.0*i
    if i>0: ev.append((tc-0.6, whoosh(0.5,400,3800,0.4)))
    ev.append((tc+0.15, erro()))
    ev.append((tc+0.65, bell(1568,0.28,1.0)))
    ev.append((tc+0.65, pop(900,0.2,0.1)))
ev.append((13.3, whoosh(0.6,300,4000,0.45)))
ev.append((13.7, impact(0.7)))
ev.append((13.75, bell(1318,0.3,1.6)))
s=mix(D,ev)+musica(D)*0.22
s/=np.abs(s).max()*1.1
import wave
w=wave.open('/home/claude/tec/aud/s.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((s*32767).astype('<i2').tobytes()); w.close()
