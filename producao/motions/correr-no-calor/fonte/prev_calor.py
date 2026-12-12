import sys; sys.path.insert(0, '/home/user/calor/tools')
import resvg_py, render_calor as R
from PIL import Image
import io
ts = [float(x) for x in sys.argv[2:]]
ims = []
for t in ts:
    b = bytes(resvg_py.svg_to_bytes(svg_string=R.frame(t + R.OFF), font_dirs=['/home/user/fonts'], skip_system_fonts=True, resources_dir='/'))
    ims.append(Image.open(io.BytesIO(b)).convert('RGB').resize((360, 640)))
n = len(ims); cols = min(n, 6); rows = (n + cols - 1) // cols
sheet = Image.new('RGB', (cols * 364, rows * 644), 'white')
for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * 364, (i // cols) * 644))
sheet.save(sys.argv[1])
