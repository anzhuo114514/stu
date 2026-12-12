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

S1 = """indoors, cafe, quiet cafe, autumn, afternoon, by window, window seat, (medium shot:1.1),
eye-level, three-quarter view, seated, reading, old book, wooden table, latte, coffee cup,
autumn leaves outside window, blurred scenery, shallow depth of field, daily life"""

S2 = """nagasaki soyo, 1girl, solo, long hair, brown hair, wavy hair, blue eyes, drooping eyes,
(large eyes:1.2), gentle smile, looking down, reading, seated, holding book,
cardigan, white blouse, pleated skirt, modest clothing"""

S3 = """fine lineart, dark brown lineart, clean lineart, flat coloring, soft gradient shading,
soft skin highlights, layered iris gradient, large detailed eyes, thick upper eyelashes,
thin lower eyelid line, (blue-gray sclera:1.2), round face, short chin, minimal nose,
grouped hair strands, fine hair strands, banded hair highlights, low contrast, high brightness,
neutral lighting, even lighting, (correct exposure:1.2), soft ambient shadows,
pastel palette, low saturation, pink beige white palette, blurred background, bokeh, anime illustration"""

NEG = """monochrome, grayscale, monochromatic, color cast, single-color image, overexposed,
blown highlights, thick paint, impasto, painterly, plastic skin, waxy skin, glossy skin,
harsh specular highlights, harsh shadows, (worst quality, low quality:1.4), bad anatomy,
bad hands, extra digits, watermark, signature, text, jpeg artifacts, 3d, cgi"""

def base():
    return {
      "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "noobai-xl-v1.1.safetensors"}},
      "2": {"class_type": "CLIPSetLastLayer", "inputs": {"clip": ["1", 1], "stop_at_clip_layer": -2}},
      "3": {"class_type": "LoraLoader", "inputs": {"model": ["1", 0], "clip": ["2", 0],
            "lora_name": "soyo_illu_duongve.safetensors", "strength_model": 0.85, "strength_clip": 0.85}},
      "6": {"class_type": "EmptyLatentImage", "inputs": {"width": 832, "height": 1216, "batch_size": 1}},
      "12": {"class_type": "VAELoader", "inputs": {"vae_name": "sdxl_vae.safetensors"}},
    }

def tail(wf, pos_node, prefix, seed, cfg=5.5):
    wf.update({
      "5": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": NEG}},
      "7": {"class_type": "KSampler", "inputs": {"model": ["3", 0], "positive": [pos_node, 0], "negative": ["5", 0],
            "latent_image": ["6", 0], "seed": seed, "steps": 28, "cfg": cfg,
            "sampler_name": "euler_ancestral", "scheduler": "karras", "denoise": 1.0}},
      "8": {"class_type": "LatentUpscaleBy", "inputs": {"samples": ["7", 0], "upscale_method": "nearest-exact", "scale_by": 1.4}},
      "9": {"class_type": "KSampler", "inputs": {"model": ["3", 0], "positive": [pos_node, 0], "negative": ["5", 0],
            "latent_image": ["8", 0], "seed": seed + 1, "steps": 14, "cfg": cfg,
            "sampler_name": "euler_ancestral", "scheduler": "karras", "denoise": 0.42}},
      "10": {"class_type": "VAEDecode", "inputs": {"samples": ["9", 0], "vae": ["12", 0]}},
      "11": {"class_type": "SaveImage", "inputs": {"images": ["10", 0], "filename_prefix": prefix}},
    })
    return wf

# A: 三段分别编码 → ConditioningConcat
wfA = base()
wfA["20"] = {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": S1}}
wfA["21"] = {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": S2}}
wfA["22"] = {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": S3}}
wfA["23"] = {"class_type": "ConditioningConcat", "inputs": {"conditioning_to": ["20", 0], "conditioning_from": ["21", 0]}}
wfA["24"] = {"class_type": "ConditioningConcat", "inputs": {"conditioning_to": ["23", 0], "conditioning_from": ["22", 0]}}
tail(wfA, "24", "P1_concat", 660101)

# B: 一整串（对照）
wfB = base()
wfB["20"] = {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": S1 + ",\n" + S2 + ",\n" + S3}}
tail(wfB, "20", "P2_flat", 660101)

# C: 只段2+段3（角色优先），不加场景
wfC = base()
wfC["20"] = {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": S2 + ",\n" + S3 + ",\ncafe, window, autumn"}}
tail(wfC, "20", "P3_charfirst", 660101)

JOBS = [("P1_concat", wfA), ("P2_flat", wfB), ("P3_charfirst", wfC)]
jobs = []
for name, wf in JOBS:
    t0 = time.time()
    r = post("/prompt", {"prompt": wf})
    jobs.append({"name": name, "pid": r.get("prompt_id"), "t0": t0, "err": r.get("error")})

res = []
for j in jobs:
    files, st = [], None
    for _ in range(220):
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
                "file": files[0] if files else None, "err": j.get("err"),
                "status": (st or {}).get("status", {}).get("status_str")})

grid = None
try:
    from PIL import Image, ImageDraw
    imgs = [(r["name"], Image.open(r["file"]).convert("RGB")) for r in res if r["file"] and os.path.exists(r["file"])]
    tw = 520
    ths = [(n, im.resize((tw, int(im.size[1] * tw / im.size[0])), Image.LANCZOS)) for n, im in imgs]
    th = max(t.size[1] for _, t in ths)
    cols = 3 if len(ths) >= 3 else len(ths)
    canvas = Image.new("RGB", (tw * cols + 12 * (cols - 1), th + 30), (22, 22, 26))
    d = ImageDraw.Draw(canvas)
    for i, (n, t) in enumerate(ths):
        x = i * (tw + 12)
        canvas.paste(t, (x, 22))
        d.text((x + 6, 5), n, fill=(238, 238, 244))
    gp = os.path.join(OUT, "ab_grid_concat.jpg")
    canvas.save(gp, "JPEG", quality=88)
    grid = {"path": gp, "bytes": os.path.getsize(gp)}
except Exception as e:
    grid = {"error": str(e)[:200]}

print(json.dumps({"results": res, "grid": grid}, ensure_ascii=False, indent=1))
