"""开衫负面词 A/B 对照：4 个种子 × 有/无负面，成对并排"""
from PIL import Image, ImageDraw
import os

D = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.normpath(os.path.join(D, "..", "shots"))

SEEDS = ["910001", "910002", "910003", "910004"]
TW = 380
BAR = 36


def find(seed, kind):
    for f in sorted(os.listdir(SHOTS)):
        if f.startswith("card_Z") and seed in f and kind in f:
            return os.path.join(SHOTS, f)
    return None


rows = []
for s in SEEDS:
    pair = []
    for kind, label in (("noCardNeg", "无开衫负面"), ("withCardNeg", "有开衫负面")):
        p = find(s, kind)
        if not p:
            print("MISS", s, kind)
            continue
        im = Image.open(p).convert("RGB")
        r = TW / im.width
        im = im.resize((TW, int(im.height * r)), Image.LANCZOS)
        pair.append((im, f"{s} {label}"))
    if pair:
        rows.append(pair)

if not rows:
    raise SystemExit("none")

ch = max(im.height for pair in rows for im, _ in pair)
canvas = Image.new("RGB", (TW * 2, (ch + BAR) * len(rows)), (20, 20, 24))
d = ImageDraw.Draw(canvas)
for ri, pair in enumerate(rows):
    for ci, (im, label) in enumerate(pair):
        x, y = ci * TW, ri * (ch + BAR)
        canvas.paste(im, (x, y + BAR))
        d.text((x + 8, y + 11), label.encode("ascii", "replace").decode(), fill=(255, 220, 90))
        d.rectangle([x, y, x + TW - 1, y + BAR - 1], outline=(78, 78, 92))

out = os.path.join(SHOTS, "card_ab_grid.jpg")
canvas.save(out, quality=90)
print("WROTE", out, canvas.size, os.path.getsize(out), "rows", len(rows))
