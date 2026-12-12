import sys, subprocess
sys.path.insert(0, '/home/user/calor/tools')
import render_calor as render, resvg_py
from multiprocessing import Pool
FPS = 30
def one(i):
    return bytes(resvg_py.svg_to_bytes(svg_string=render.frame(i / FPS), font_dirs=['/home/user/fonts'], skip_system_fonts=True, resources_dir='/'))
if __name__ == '__main__':
    out = sys.argv[1]
    n = int(render.DUR * FPS)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'png', '-i', '-',
                           '-i', '/home/user/calor/aud/mix_new.wav', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p',
                           '-profile:v', 'high', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', out], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for k, b in enumerate(p.imap(one, range(n), chunksize=4)):
            ff.stdin.write(b)
            if k % 300 == 0: print(k, n, flush=True)
    ff.stdin.close(); ff.wait(); print('fim', ff.returncode)
