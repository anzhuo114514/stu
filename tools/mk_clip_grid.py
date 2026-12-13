"""clip 强度对照拼图：model/clip 解耦实验"""
from PIL import Image, ImageDraw
import os

D = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.normpath(os.path.join(D, "..", "shots"))

items = [
    ("clip_C1_m65_c65.png", "C1  m0.65 c0.65  baseline"),
    ("clip_C2_m65_c40.png", "C2  m0.65 c0.40"),
    ("clip_C3_m65_c20.png", "C3  m0.65 c0.20"),
    ("clip_C4_m80_c40.png", "C4  m0.80 c0.40"),
    ("clip_C5_m80_c20.png", "C5  m0.80 c0.20"),
    ("clip_C6_m100_c30.png", "C6  m1.00 c0.30"),
]

TW = 480
loaded = []
for fn, label in items:
    p = os.path.join(SHOTS, fn)
    if not os.path.exists(p):
        print("MISS", fn); continue
    im = Image.open(p).convert("RGB")
    r = TW / im.width
    loaded.append((im.resize((TW, int(im.height * r)), Image.LANCZOS), label))

cw = TW
ch = max(i.height for i, _ in loaded)
BAR = 40
COLS = 3
ROWS = (len(loaded) + COLS - 1) // COLS
canvas = Image.new("RGB", (cw * COLS, (ch + BAR) * ROWS), (20, 20, 24))
d = ImageDraw.Draw(canvas)
for idx, (im, label) in enumerate(loaded):
    c, r = idx % COLS, idx // COLS
    x, y = c * cw, r * (ch + BAR)
    canvas.paste(im, (x, y + BAR))
    d.text((x + 8, y + 13), label, fill=(240, 240, 240))
    d.rectangle([x, y, x + cw - 1, y + BAR - 1], outline=(80, 80, 92))

out = os.path.join(SHOTS, "clip_test_grid.jpg")
canvas.save(out, quality=90)
print("WROTE", out, canvas.size, os.path.getsize(out))
