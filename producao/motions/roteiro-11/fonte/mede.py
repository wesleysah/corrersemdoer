import sys, io
sys.path.insert(0, '/home/user/r11/tools')
import render, resvg_py
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
render.bg = lambda kind: ''
render.mini = lambda *a, **k: ''
def bbox(t):
    png = resvg_py.svg_to_bytes(svg_string=render.frame(t), font_dirs=['/home/user/fonts'], skip_system_fonts=True, resources_dir='/')
    im = Image.open(io.BytesIO(bytes(png))).split()[-1]
    b = im.point(lambda a: 255 if a > 20 else 0).getbbox()
    return t, b
if __name__ == '__main__':
    O = render.OFF
    jobs = []
    for nome, a, b, _ in render.CENAS:
        a2 = max(a, 0) + 0.8; b2 = min(b, render.VOZ_DUR + 1.5) - 0.35
        n = 12
        jobs += [(nome, O + a2 + (b2 - a2) * i / (n - 1)) for i in range(n)]
    with ProcessPoolExecutor(4) as ex: res = list(ex.map(bbox, [t for _, t in jobs]))
    from collections import defaultdict
    agg = defaultdict(lambda: [9999, -1])
    for (nome, _), (t, bb) in zip(jobs, res):
        if bb is None: continue
        top, bot = bb[1] / 3, bb[3] / 3
        agg[nome][0] = min(agg[nome][0], top); agg[nome][1] = max(agg[nome][1], bot)
        if '-v' in sys.argv: print(nome, f'{t-O:.2f}', f'top {top:.1f} bot {bot:.1f}')
    for nome, (top, bot) in agg.items():
        print(f'{nome:6s} topo {top:6.1f} fim {bot:6.1f}  margem cima {top:5.1f}  baixo {640-bot:5.1f}  ajuste dy {((640-bot)-top)/2:+.1f}')
