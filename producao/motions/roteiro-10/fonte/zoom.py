import sys, io
sys.path.insert(0, '/home/user/r10/tools')
import render, resvg_py
from PIL import Image
# zoom.py out t x0 y0 x1 y1 (layout px) [t x0 y0 x1 y1 ...]
out = sys.argv[1]; a = sys.argv[2:]
ims = []
for i in range(0, len(a), 5):
    t, x0, y0, x1, y1 = map(float, a[i:i+5])
    png = resvg_py.svg_to_bytes(svg_string=render.frame(t), font_dirs=['/home/user/fonts'], skip_system_fonts=True, resources_dir='/')
    im = Image.open(io.BytesIO(bytes(png))).convert('RGB').crop((int(x0*3), int(y0*3), int(x1*3), int(y1*3)))
    ims.append(im)
h = max(i.height for i in ims); W = sum(i.width for i in ims)
S = Image.new('RGB', (W, h), 'white'); x = 0
for im in ims: S.paste(im, (x, 0)); x += im.width
S.thumbnail((1800, 1100)); S.save(out)
