import glob, subprocess, numpy as np, cv2, os
from PIL import Image
import sys; sys.path.insert(0,'/home/claude/sb')
from tela2 import barra
MOV='/home/claude/anim/mov/'; OUT='/home/claude/corrersemdoer/video/app/'
def frames(nome): return sorted(glob.glob(f'{MOV}{nome}_*.jpg'))
SEQ={
 'corre':   lambda: frames('c1')[15:135],
 'caminha': lambda: frames('cam4'),
 'jornada': lambda: (lambda f: f + [f[-1]]*20 + f[::-1] + [f[0]]*20)(frames('c5')[10:215]),
 'forca':   lambda: (lambda f: [f[0]]*20 + f + [f[-1]]*20 + f[::-1])(frames('c7')[20:140]),
 'evolucao':lambda: frames('c8') + [frames('c8')[-1]]*40,
}
for nome,fn in SEQ.items():
    fs=fn(); tmp=OUT+nome+'.tmp.mp4'
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','540x1170','-r','30','-i','-','-an','-c:v','libx264','-preset','slow','-crf','27','-pix_fmt','yuv420p','-movflags','+faststart',tmp],stdin=subprocess.PIPE)
    cache={}
    for i,f in enumerate(fs):
        if f not in cache:
            im=Image.fromarray(cv2.cvtColor(cv2.imread(f),cv2.COLOR_BGR2RGB)); im=barra(im).resize((540,1170),Image.LANCZOS)
            cache={f:np.array(im).tobytes()}
            if i==0: im.save(OUT+nome+'.jpg',quality=82)
        p.stdin.write(cache[f])
    p.stdin.close(); p.wait(); os.rename(tmp,OUT+nome+'.mp4')
    print(nome,len(fs)/30,'s',os.path.getsize(OUT+nome+'.mp4')//1024,'KB')
