"""Mede margem de cima e de baixo (em px do 360x640) do conteúdo de cada quadro, comparando com o fundo puro."""
import sys, io
sys.path.insert(0, '/home/user/r3/tools')
import render as R, resvg_py, numpy as np
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
def ras(svg):
    png = resvg_py.svg_to_bytes(svg_string=svg, font_dirs=['/home/user/fonts'], skip_system_fonts=True, resources_dir='/')
    return np.asarray(Image.open(io.BytesIO(bytes(png))).convert('RGB')).astype(int)
def kind_at(v):
    cur = 0
    for i, c in enumerate(R.CENAS):
        if v >= c[1] - 0.15: cur = i
    return R.CENAS[cur][3]
def one(t):
    v = R.k(t)
    a = ras(R.frame(t))
    b = ras(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {R.W} {R.H}" width="1080" height="1920">{R.DEFS}{R.bg(kind_at(v))}</svg>')
    d = np.abs(a - b).sum(axis=2) > 40
    rows = np.where(d.any(axis=1))[0]
    if len(rows) == 0: return t, None, None
    return t, rows[0] / 3, (1920 - 1 - rows[-1]) / 3
if __name__ == '__main__':
    ts = [float(x) for x in sys.argv[1:]]
    with ProcessPoolExecutor(4) as ex:
        for t, top, bot in ex.map(one, ts):
            print(f't={t:6.2f}  cima={top}  baixo={bot}' if top is not None else f't={t} vazio')
