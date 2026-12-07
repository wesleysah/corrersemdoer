import sys, os, subprocess, numpy as np
from cenas import *
def render(nome, t0, t1, fn):
    tmp = OUT + nome + '.tmp.mp4'; fim = OUT + nome + '.mp4'
    if os.path.exists(fim): return
    p = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
        '-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-r',str(FPS),tmp], stdin=subprocess.PIPE)
    n0 = round(t0 * FPS); n1 = round(t1 * FPS)
    for k in range(n0, n1):
        fr = fn(k / FPS)
        p.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
    if p.returncode == 0: os.rename(tmp, fim)
ids = [int(x) for x in sys.argv[1:]]
for i in ids:
    if i < len(S): render(f'c{i:02d}', S[i].t0, S[i].t1, lambda tg, i=i: frame(tg, i))
    else: render('preco', PRECO.t0, PRECO.t1, frame_preco)
    print('ok', i, flush=True)
