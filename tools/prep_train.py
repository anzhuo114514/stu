import json
import os
import shutil

from PIL import Image

SRC = 'C:/Users/minec/Desktop/lan-browser-bridge/.tmp/train_sfw'
RAW = 'C:/Users/minec/Desktop/lan-browser-bridge/.tmp/train_raw'
OUT = 'C:/Users/minec/Desktop/lan-browser-bridge/.tmp/train_final'

# 人工筛过：单人、正脸或半侧、五官清晰、无文字遮挡
PICK_SFW = ['00', '04', '07', '11', '17', '19', '21', '22', '23', '25', '26', '30', '31', '33', '37']
PICK_RAW = ['01', '07', '08', '25']

# 每张的服装/场景描述，用于 caption
DESC = {
    '00': 'school uniform, blue blazer, holding bread, blue background, upper body',
    '04': 'school uniform, white shirt, classroom, standing, upper body',
    '07': 'lying on red roses, white dress, looking at viewer, upper body',
    '11': 'school uniform, sitting, library, looking at viewer',
    '17': 'school uniform, grin, peace sign, white background, upper body',
    '19': 'school uniform, pleated skirt, window, side view, cowboy shot',
    '21': 'school uniform, sitting on chair, window light, side view',
    '22': 'school uniform, classroom, side profile, looking away',
    '23': 'school uniform, kneeling, wooden floor, indoors',
    '25': 'white dress, standing, blue background, upper body',
    '26': 'navy dress, arms crossed, looking at viewer, upper body',
    '30': 'school uniform, standing, classroom, full body',
    '31': 'school uniform, sitting, window light, full body',
    '33': 'school uniform, looking at viewer, upper body',
    '37': 'sailor uniform, sitting, looking at viewer',
    'r01': 'japanese clothes, white and blue, standing, upper body',
    'r07': 'black pantyhose, sitting, indoors, full body',
    'r08': 'school uniform, lying, looking at viewer',
    'r25': 'navy dress, standing, looking at viewer, upper body',
}

os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    os.remove(os.path.join(OUT, f))

made = []
for tag in PICK_SFW:
    hits = [f for f in os.listdir(SRC) if f.startswith('sfw_' + tag + '_')]
    if not hits:
        continue
    src = os.path.join(SRC, hits[0])
    im = Image.open(src).convert('RGB')
    w, h = im.size
    scale = 1024 / min(w, h) if min(w, h) < 1024 else 1.0
    if scale > 1.0:
        im = im.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
    name = 'soyo_' + tag
    im.save(os.path.join(OUT, name + '.jpg'), 'JPEG', quality=95)
    open(os.path.join(OUT, name + '.txt'), 'w').write(
        'nagasaki soyo, 1girl, solo, brown hair, long hair, blue eyes, ' + DESC.get(tag, '') + ', anime illustration')
    made.append(name)

for tag in PICK_RAW:
    hits = [f for f in os.listdir(RAW) if f.startswith('soyo_' + tag + '_')]
    if not hits:
        continue
    src = os.path.join(RAW, hits[0])
    im = Image.open(src).convert('RGB')
    w, h = im.size
    scale = 1024 / min(w, h) if min(w, h) < 1024 else 1.0
    if scale > 1.0:
        im = im.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
    name = 'soyo_r' + tag
    im.save(os.path.join(OUT, name + '.jpg'), 'JPEG', quality=95)
    open(os.path.join(OUT, name + '.txt'), 'w').write(
        'nagasaki soyo, 1girl, solo, brown hair, long hair, blue eyes, ' + DESC.get('r' + tag, '') + ', anime illustration')
    made.append(name)

print(json.dumps({'count': len(made), 'files': made}, ensure_ascii=False, indent=1))
