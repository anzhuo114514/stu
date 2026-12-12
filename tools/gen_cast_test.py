import json, os, time, urllib.request

API = "http://127.0.0.1:8189"
OUT = "/workload/inference/outputs"

def get(p, t=25):
    with urllib.request.urlopen(API + p, timeout=t) as r:
        return json.loads(r.read().decode())

def post(p, obj, t=60):
    req = urllib.request.Request(API + p, data=json.dumps(obj).encode(),
                                 headers={"content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=t) as r:
        return json.loads(r.read().decode())

# 同一构图，只换角色标签 —— 测底模认不认这个人
FRAME = """standing, upper body, looking at viewer, arms at sides, simple background, white background,
clean lineart, flat coloring, anime coloring, detailed eyes, neutral lighting, (correct exposure:1.2)"""

NEG = """(worst quality, low quality:1.4), lowres, bad anatomy, bad hands, extra digits, missing fingers,
watermark, signature, text, jpeg artifacts, thick paint, painterly, plastic skin, 3d, cgi,
(global color cast:1.3), (monochrome:1.2), overexposed"""

CHARS = [
    ("01_soyo", "nagasaki soyo, brown hair, long wavy hair, blue eyes, gentle smile", True),
    ("02_anon", "chihaya anon, pink hair, long hair, blue eyes, grin", False),
    ("03_tomori", "takamatsu tomori, grey hair, short hair, yellow eyes, expressionless", False),
    ("04_nina", "iseri nina, black hair, short hair, blue eyes, angry", False),
    ("05_momoka", "kawaragi momoka, blonde hair, medium hair, blue eyes, smile", False),
    ("06_hitori", "gotoh hitori, pink hair, long hair, blue eyes, nervous, (bocchi:1.1)", False),
    ("07_yui", "hirasawa yui, brown hair, short hair, brown eyes, smile", False),
    ("08_mio", "akiyama mio, black hair, long hair, blue eyes, shy", False),
]

def build(tags, prefix, seed, with_lora):
    wf = {
      "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "noobai-xl-v1.1.safetensors"}},
      "2": {"class_type": "CLIPSetLastLayer", "inputs": {"clip": ["1", 1], "stop_at_clip_layer": -2}},
      "4": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": "1girl, solo, " + tags + ",\n" + FRAME}},
      "5": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": NEG}},
      "6": {"class_type": "EmptyLatentImage", "inputs": {"width": 832, "height": 1216, "batch_size": 1}},
      "7": {"class_type": "KSampler", "inputs": {"model": ["3", 0], "positive": ["4", 0], "negative": ["5", 0],
            "latent_image": ["6", 0], "seed": seed, "steps": 26, "cfg": 5.5,
            "sampler_name": "euler_ancestral", "scheduler": "karras", "denoise": 1.0}},
      "10": {"class_type": "VAEDecode", "inputs": {"samples": ["7", 0], "vae": ["12", 0]}},
      "11": {"class_type": "SaveImage", "inputs": {"images": ["10", 0], "filename_prefix": prefix}},
      "12": {"class_type": "VAELoader", "inputs": {"vae_name": "sdxl_vae.safetensors"}},
    }
    if with_lora:
        wf["3"] = {"class_type": "LoraLoader", "inputs": {"model": ["1", 0], "clip": ["2", 0],
                 "lora_name": "soyo_illu_duongve.safetensors", "strength_model": 0.85, "strength_clip": 0.85}}
    else:
        wf.pop("3", None)
        wf["4"]["inputs"]["clip"] = ["2", 0]
        wf["5"]["inputs"]["clip"] = ["2", 0]
        wf["7"]["inputs"]["model"] = ["1", 0]
    return wf

jobs = []
for i, (name, tags, lora) in enumerate(CHARS):
    t0 = time.time()
    r = post("/prompt", {"prompt": build(tags, "cast_" + name, 770000 + i, lora)})
    jobs.append({"name": name, "pid": r.get("prompt_id"), "t0": t0})

res = []
for j in jobs:
    files, st = [], None
    for _ in range(200):
        time.sleep(1.2)
        try:
            h = get("/history/" + j["pid"], 15)
        except Exception:
            continue
        if j["pid"] in h:
            st = h[j["pid"]]
            outs = (st.get("outputs") or {}).get("11", {}).get("images", [])
            files = [os.path.join(OUT, o.get("subfolder", ""), o["filename"]) for o in outs]
            break
    res.append({"name": j["name"], "secs": round(time.time() - j["t0"], 1),
                "file": files[0] if files else None})

grid = None
try:
    from PIL import Image, ImageDraw
    imgs = [(r["name"], Image.open(r["file"]).convert("RGB")) for r in res if r["file"] and os.path.exists(r["file"])]
    tw = 320
    ths = [(n, im.resize((tw, int(im.size[1] * tw / im.size[0])), Image.LANCZOS)) for n, im in imgs]
    th = max(t.size[1] for _, t in ths)
    cols = 4
    rows = (len(ths) + cols - 1) // cols
    canvas = Image.new("RGB", (tw * cols + 8 * (cols + 1), (th + 20) * rows + 8 * (rows + 1)), (20, 20, 24))
    d = ImageDraw.Draw(canvas)
    for i, (n, t) in enumerate(ths):
        c, r2 = i % cols, i // cols
        x = 8 + c * (tw + 8)
        y = 8 + r2 * (th + 20 + 8)
        canvas.paste(t, (x, y + 18))
        d.text((x + 2, y + 3), n, fill=(225, 228, 235))
    gp = os.path.join(OUT, "cast_grid.jpg")
    canvas.save(gp, "JPEG", quality=88)
    grid = {"path": gp, "bytes": os.path.getsize(gp), "size": list(canvas.size)}
except Exception as e:
    grid = {"error": str(e)[:200]}

print(json.dumps({"results": res, "grid": grid}, ensure_ascii=False, indent=1))
