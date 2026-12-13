"""校服加权 vs 开衫负面：2x2 对照"""
from PIL import Image, ImageDraw
import os

D = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.normpath(os.path.join(D, "..", "shots"))

LAYOUT = [
    [("uniw_P1_plain_noCardNeg.png", "plain uni / NO neg"),
     ("uniw_P2_plain_withCardNeg.png", "plain uni / WITH neg")],
    [("uniw_P3_weighted_noCardNeg.png", "weighted uni / NO neg"),
     ("uniw_P4_weighted_withCardNeg.png", "weighted uni / WITH neg")],
]

TW = 420
BAR = 38
loaded_rows = []
for row in LAYOUT:
    r = []
    for fn, label in row:
        p = os.path.join(SHOTS, fn)
        if not os.path.exists(p):
            print("MISS", fn); continue
        im = Image.open(p).convert("RGB")
        k = TW / im.width
        r.append((im.resize((TW, int(im.height * k)), Image.LANCZOS), label))
    if r:
        loaded_rows.append(r)

ch = max(im.height for row in loaded_rows for im, _ in row)
canvas = Image.new("RGB", (TW * 2, (ch + BAR) * len(loaded_rows)), (20, 20, 24))
d = ImageDraw.Draw(canvas)
for ri, row in enumerate(loaded_rows):
    for ci, (im, label) in enumerate(row):
        x, y = ci * TW, ri * (ch + BAR)
        canvas.paste(im, (x, y + BAR))
        d.text((x + 8, y + 12), label.encode("ascii", "replace").decode(), fill=(255, 220, 90))
        d.rectangle([x, y, x + TW - 1, y + BAR - 1], outline=(78, 78, 92))

out = os.path.join(SHOTS, "uniweight_grid.jpg")
canvas.save(out, quality=90)
print("WROTE", out, canvas.size, os.path.getsize(out))
