"""把入选的补充候选放大确认（单人、脸清晰、无多角色）"""
from PIL import Image, ImageDraw
import os, glob

D = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(D, ".."))
TMP = os.path.join(ROOT, ".tmp")

PICKS = [
    ("train_sfw", "sfw_01_152481851.jpg", "27 singing"),
    ("train_sfw", "sfw_02_151742802.png", "28 pizza"),
    ("train_sfw", "sfw_05_149473412.png", "30 window read"),
    ("train_sfw", "sfw_13_146495589.png", "37 seaside"),
    ("train_sfw", "sfw_15_145795178.jpg", "38 walking"),
    ("train_sfw", "sfw_18_145254122.jpg", "40 portrait"),
    ("train_sfw", "sfw_24_142529275.png", "42 sitting"),
    ("train_sfw", "sfw_27_137740361.jpg", "43 maid"),
    ("train_sfw", "sfw_34_132671756.png", "47 ?? "),
    ("train_sfw", "sfw_35_132608757.png", "48 blazer"),
    ("train_sfw", "sfw_36_132377229.jpg", "49 station"),
    ("train_sfw", "sfw_38_131397315.png", "50 glassbox"),
    ("train_raw", "soyo_15_153076218.png", "9? band"),
    ("train_raw", "soyo_16_153050951.png", "10? white"),
    ("train_raw", "soyo_20_153043876.jpg", "14? leaning"),
    ("train_raw", "soyo_29_152965783.png", "22? chinese"),
]

TW = 460
imgs = []
for folder, fn, label in PICKS:
    p = os.path.join(TMP, folder, fn)
    if not os.path.exists(p):
        print("MISS", p)
        continue
    im = Image.open(p).convert("RGB")
    r = TW / im.width
    imgs.append((im.resize((TW, max(1, int(im.height * r))), Image.LANCZOS), label))

if not imgs:
    raise SystemExit("none")

BAR = 34
COLS = 4
ch = max(i.height for i, _ in imgs)
ROWS = (len(imgs) + COLS - 1) // COLS
canvas = Image.new("RGB", (TW * COLS, (ch + BAR) * ROWS), (20, 20, 24))
d = ImageDraw.Draw(canvas)
for idx, (im, label) in enumerate(imgs):
    c, r = idx % COLS, idx // COLS
    x, y = c * TW, r * (ch + BAR)
    canvas.paste(im, (x, y + BAR))
    d.text((x + 6, y + 4), f"[{idx}] {label}", fill=(255, 220, 80))
    d.rectangle([x, y, x + TW - 1, y + BAR - 1], outline=(70, 70, 84))

out = os.path.join(ROOT, "shots", "train_pick_verify.jpg")
canvas.save(out, quality=90)
print("WROTE", out, canvas.size, "count", len(imgs))
