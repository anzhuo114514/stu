import glob
import os
import sys

from PIL import Image, ImageDraw

# python mkgrid.py <glob> <out> [cols] [thumbWidth]
pattern = sys.argv[1] if len(sys.argv) > 1 else 'shots/px_*.png'
out = sys.argv[2] if len(sys.argv) > 2 else 'shots/grid.jpg'
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 4
tw = int(sys.argv[4]) if len(sys.argv) > 4 else 420

files = sorted(glob.glob(pattern))
files = [f for f in files if os.path.getsize(f) > 200000]
if not files:
    print('no files for ' + pattern)
    sys.exit(1)

thumbs = []
for f in files:
    try:
        im = Image.open(f).convert('RGB')
    except Exception:
        continue
    h = int(im.size[1] * tw / im.size[0])
    thumbs.append((os.path.basename(f), im.resize((tw, h), Image.LANCZOS)))

if not thumbs:
    print('no readable images')
    sys.exit(1)

th = max(t.size[1] for _, t in thumbs)
rows = (len(thumbs) + cols - 1) // cols
pad = 8
label = 18
canvas = Image.new('RGB', (tw * cols + pad * (cols + 1), (th + label) * rows + pad * (rows + 1)), (20, 20, 24))
d = ImageDraw.Draw(canvas)

for i, (name, t) in enumerate(thumbs):
    c, r = i % cols, i // cols
    x = pad + c * (tw + pad)
    y = pad + r * (th + label + pad)
    canvas.paste(t, (x, y + label))
    d.text((x + 2, y + 3), name.replace('.png', '').replace('.jpg', '').replace('px_', '#'), fill=(210, 214, 222))

canvas.save(out, 'JPEG', quality=86)
print('%d images -> %s  %s  %.1f KB' % (len(thumbs), out, canvas.size, os.path.getsize(out) / 1024))
