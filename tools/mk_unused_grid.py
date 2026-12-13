"""把未进训练集的候选拼成质检图，供人工筛选扩训素材"""
from PIL import Image, ImageDraw
import os, glob, re, json

D = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(D, ".."))
TMP = os.path.join(ROOT, ".tmp")

# 已进训练集的 id
used_final = set()
for f in glob.glob(os.path.join(TMP, "train_final", "soyo_*.jpg")):
    pass  # train_final 里是改名后的，用 prep_train 的 PICK 列表更准

PICK_SFW = ['00', '04', '07', '11', '17', '19', '21', '22', '23', '25', '26', '30', '31', '33', '37']
PICK_RAW = ['01', '07', '08', '25']

# 收集候选 id + tags
cands = {}
for fn in ("picked.json", "picked2.json"):
    p = os.path.join(TMP, fn)
    if not os.path.exists(p):
        continue
    j = json.load(open(p, encoding="utf-8", errors="replace"))
    for it in j.get("picked", []):
        cands[it["id"]] = it

# 已下载文件
files = {}
for folder in ("train_raw", "train_sfw"):
    for f in glob.glob(os.path.join(TMP, folder, "*")):
        m = re.search(r"(\d{9})", os.path.basename(f))
        if m and m.group(1) not in files:
            files[m.group(1)] = f

# 已经在 train_final 用掉的 id（通过 raw/sfw 编号反查）
used_ids = set()
for tag in PICK_SFW:
    for f in glob.glob(os.path.join(TMP, "train_sfw", "sfw_%s_*" % tag)):
        m = re.search(r"(\d{9})", os.path.basename(f))
        if m:
            used_ids.add(m.group(1))
for tag in PICK_RAW:
    for f in glob.glob(os.path.join(TMP, "train_raw", "soyo_%s_*" % tag)):
        m = re.search(r"(\d{9})", os.path.basename(f))
        if m:
            used_ids.add(m.group(1))

unused = [(k, files[k]) for k in files if k not in used_ids]
unused.sort(key=lambda x: x[0], reverse=True)

TW = 300
BAR = 34
COLS = 8
imgs = []
for k, p in unused:
    try:
        im = Image.open(p).convert("RGB")
    except Exception:
        continue
    r = TW / im.width
    im = im.resize((TW, max(1, int(im.height * r))), Image.LANCZOS)
    tags = cands.get(k, {}).get("tags") or []
    # 挑几个关键标签
    keep = [t for t in tags if t in ("R-18", "制服", "長崎そよ", "MyGO!!!!!", "百合", "巨乳",
                                      "插画", "女の子", "千早愛音", "若葉睦", "AI生成")]
    label = k[-6:] + " " + "/".join(keep[:3])
    imgs.append((im, label))

if not imgs:
    raise SystemExit("no unused images")

ch = max(i.height for i, _ in imgs)
ROWS = (len(imgs) + COLS - 1) // COLS
canvas = Image.new("RGB", (TW * COLS, (ch + BAR) * ROWS), (20, 20, 24))
d = ImageDraw.Draw(canvas)
for idx, (im, label) in enumerate(imgs):
    c, r = idx % COLS, idx // COLS
    x, y = c * TW, r * (ch + BAR)
    canvas.paste(im, (x, y + BAR))
    d.text((x + 5, y + 4), str(idx), fill=(255, 220, 80))
    d.text((x + 5, y + 18), label.encode("ascii", "replace").decode()[:44], fill=(200, 200, 210))

out = os.path.join(ROOT, "shots", "train_candidates_unused.jpg")
canvas.save(out, quality=88)
print("WROTE", out, canvas.size, "count", len(imgs))
for i, (k, p) in enumerate(unused):
    print(i, k, os.path.basename(p))
