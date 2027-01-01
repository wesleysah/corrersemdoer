import sys, io
sys.path.insert(0, '/home/user/resp/tools')
import render, resvg_py
from PIL import Image, ImageDraw
from concurrent.futures import ProcessPoolExecutor
def one(x):
    png = resvg_py.svg_to_bytes(svg_string=render.frame(x), font_dirs=['/home/user/fonts'], skip_system_fonts=True, resources_dir='/')
    return Image.open(io.BytesIO(bytes(png))).convert('RGB')
if __name__ == '__main__':
    out = sys.argv[1]; cols = int(sys.argv[2]); sc = float(sys.argv[3]); ts = [float(x) for x in sys.argv[4:]]
    with ProcessPoolExecutor(4) as ex: ims = list(ex.map(one, ts))
    w, h = int(1080 * sc), int(1920 * sc)
    rows = (len(ims) + cols - 1) // cols
    S = Image.new('RGB', (w * cols, (h + 22) * rows), 'white'); d = ImageDraw.Draw(S)
    for i, (t, im) in enumerate(zip(ts, ims)):
        x, y = (i % cols) * w, (i // cols) * (h + 22)
        S.paste(im.resize((w, h)), (x, y + 22)); d.text((x + 4, y + 4), f't={t:.2f} v={t-render.OFF:.2f}', fill='black')
    S.save(out)
