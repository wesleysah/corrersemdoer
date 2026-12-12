import sys, io
sys.path.insert(0, '/home/user/r1/tools')
import render as R, resvg_py, numpy as np
from PIL import Image
def png(svg):
    return np.asarray(Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg, font_dirs=['/home/user/fonts'], skip_system_fonts=True, resources_dir='/')))).convert('RGB')).astype(int)
def bbox(t, kind):
    a = png(R.frame(t))
    b = png(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {R.W} {R.H}" width="1080" height="1920">{R.DEFS}{R.bg(kind)}</svg>')
    d = np.abs(a - b).sum(2) > 40
    rows = np.where(d.any(1))[0]
    return rows[0] / 3, rows[-1] / 3, (640 - rows[-1] / 3)
for t, kind in [(float(x.split(':')[0]), x.split(':')[1]) for x in sys.argv[1:]]:
    top, bot, mb = bbox(t, kind)
    print(f't={t}: topo {top:.1f}  base {bot:.1f}  margem cima {top:.1f}  baixo {mb:.1f}  dif {top-mb:+.1f}')
