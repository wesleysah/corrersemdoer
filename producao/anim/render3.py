import sys, os, subprocess, numpy as np
from cenas3 import *
OUT2='/home/claude/anim/out3/'; os.makedirs(OUT2, exist_ok=True)
def render(nome, t0, t1, fn):
    tmp = OUT2 + nome + '.tmp.mp4'; fim = OUT2 + nome + '.mp4'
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
    elif i == 11: render('c10p', S[10].t0, P0, lambda tg: frame(tg, 10))
    elif i == 12: render('preco', P0, PRECO_FIM, frame_preco)
    elif i == 13: render('c10f', S[10].t0, F0, lambda tg: frame(tg, 10))
    elif i == 14: render('fim', F0, FIM_FIM, frame_fim)
    print('ok', i, flush=True)
