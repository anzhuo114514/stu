import json, os, time, urllib.request

API = "http://127.0.0.1:8189"
OUT = "/workload/inference/outputs"

def get(p, t=20):
    with urllib.request.urlopen(API + p, timeout=t) as r:
        return json.loads(r.read().decode())

def post(p, obj, t=60):
    req = urllib.request.Request(API + p, data=json.dumps(obj).encode(),
                                 headers={"content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=t) as r:
        return json.loads(r.read().decode())

# Lilax 那张的骨架：旗袍 + 玫瑰满版 + 斜躺 + 单手过头 + 白边框
SCENE = """She lies on her back among a bed of red roses, one arm raised above her head, the other bent near her face,
looking up at the camera with a faint blush and half-closed eyes, three-quarter body seen from above."""
TAGS = """1girl, solo, nagasaki soyo, brown hair, long wavy hair, blue eyes, half-closed eyes, blush,
black chinese dress, halterneck, gold trim, rose pattern, hair flower, lying, on back,
one arm up, looking at viewer, red roses, flower background, white border"""

STYLE_A = """clean lineart, cel shading, hard shadow, single light source from upper left,
high contrast, detailed eyes, anime coloring, crisp edges, two-tone shading"""

STYLE_B = """clean lineart, cel shading, (hard shadow:1.25), (single light source:1.2),
(high contrast:1.2), detailed eyes, anime coloring, (cool shadow:1.1), rim light"""

NEG = """(worst quality, low quality:1.4), lowres, bad anatomy, bad hands, extra digits, missing fingers,
watermark, signature, text, jpeg artifacts, thick paint, painterly, oil painting, soft focus,
blurry, haze, overexposed, 3d, cgi, plastic, deformed face, cross-eyed"""

BASE = SCENE + "\n" + TAGS

VARIANTS = [
    ("L1_noobai_cel", "noobai-xl-v1.1.safetensors", BASE + ",\n" + STYLE_A, 5.5),
    ("L2_noobai_hard", "noobai-xl-v1.1.safetensors", BASE + ",\n" + STYLE_B, 6.0),
    ("L3_prefect_cel", "prefect-illustrious-v1.safetensors", BASE + ",\n" + STYLE_A, 5.0),
    ("L4_noobai_artist", "noobai-xl-v1.1.safetensors",
     "feipin_zhanshi, sincos,\n" + BASE + ",\n" + STYLE_B, 6.0),
]

def build(text, prefix, seed, ckpt, cfg):
    return {
      "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": ckpt}},
      "2": {"class_type": "CLIPSetLastLayer", "inputs": {"clip": ["1", 1], "stop_at_clip_layer": -2}},
      "3": {"class_type": "LoraLoader", "inputs": {"model": ["1", 0], "clip": ["2", 0],
            "lora_name": "soyo_illu_duongve.safetensors", "strength_model": 0.85, "strength_clip": 0.85}},
      "4": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": text}},
      "5": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": NEG}},
      "6": {"class_type": "EmptyLatentImage", "inputs": {"width": 832, "height": 1216, "batch_size": 1}},
      "7": {"class_type": "KSampler", "inputs": {"model": ["3", 0], "positive": ["4", 0], "negative": ["5", 0],
            "latent_image": ["6", 0], "seed": seed, "steps": 28, "cfg": cfg,
            "sampler_name": "euler_ancestral", "scheduler": "karras", "denoise": 1.0}},
      "8": {"class_type": "LatentUpscaleBy", "inputs": {"samples": ["7", 0], "upscale_method": "nearest-exact", "scale_by": 1.4}},
      "9": {"class_type": "KSampler", "inputs": {"model": ["3", 0], "positive": ["4", 0], "negative": ["5", 0],
            "latent_image": ["8", 0], "seed": seed + 1, "steps": 14, "cfg": cfg,
            "sampler_name": "euler_ancestral", "scheduler": "karras", "denoise": 0.42}},
      "10": {"class_type": "VAEDecode", "inputs": {"samples": ["9", 0], "vae": ["12", 0]}},
      "11": {"class_type": "SaveImage", "inputs": {"images": ["10", 0], "filename_prefix": prefix}},
      "12": {"class_type": "VAELoader", "inputs": {"vae_name": "sdxl_vae.safetensors"}},
    }

jobs = []
for i, (name, ckpt, text, cfg) in enumerate(VARIANTS):
    t0 = time.time()
    r = post("/prompt", {"prompt": build(text, name, 880011 + i, ckpt, cfg)})
    jobs.append({"name": name, "pid": r.get("prompt_id"), "t0": t0})

res = []
for j in jobs:
    files, st = [], None
    for _ in range(240):
        time.sleep(1.5)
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
                "file": files[0] if files else None,
                "status": (st or {}).get("status", {}).get("status_str")})

grid = None
try:
    from PIL import Image, ImageDraw
    imgs = [(r["name"], Image.open(r["file"]).convert("RGB")) for r in res if r["file"] and os.path.exists(r["file"])]
    tw = 520
    ths = [(n, im.resize((tw, int(im.size[1] * tw / im.size[0])), Image.LANCZOS)) for n, im in imgs]
    th = max(t.size[1] for _, t in ths)
    canvas = Image.new("RGB", (tw * 2 + 12, th * 2 + 44), (22, 22, 26))
    d = ImageDraw.Draw(canvas)
    for i, (n, t) in enumerate(ths):
        x, y = (i % 2) * (tw + 12), (i // 2) * (th + 22) + 22
        canvas.paste(t, (x, y))
        d.text((x + 6, y - 17), n, fill=(238, 238, 244))
    gp = os.path.join(OUT, "ab_grid_lilax.jpg")
    canvas.save(gp, "JPEG", quality=88)
    grid = {"path": gp, "bytes": os.path.getsize(gp)}
except Exception as e:
    grid = {"error": str(e)[:200]}

print(json.dumps({"results": res, "grid": grid}, ensure_ascii=False, indent=1))
