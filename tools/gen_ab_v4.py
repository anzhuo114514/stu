import json, os, time, urllib.request

API = "http://127.0.0.1:8188"
OUT = "/workload/inference/outputs"

def get(p, t=20):
    with urllib.request.urlopen(API + p, timeout=t) as r:
        return json.loads(r.read().decode())

def post(p, obj, t=60):
    req = urllib.request.Request(API + p, data=json.dumps(obj).encode(),
                                 headers={"content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=t) as r:
        return json.loads(r.read().decode())

STYLE = """painterly brushwork, thick paint on skin and cloth, soft airbrush gradient, delicate lineart,
detailed skin, subsurface scattering, glossy lips, soft blush, (natural skin tone:1.15),
(overcast soft light:1.2), neutral white balance,
shallow depth of field, (out of focus background:1.2), film grain, balanced exposure,
subtle rim light, gentle fill light"""

CHAR = """solo, 1girl, nagasaki soyo, (blue eyes:1.25), long wavy brown hair, parted bangs,
soft round face, gentle closed-mouth smile, half-closed eyes, slender"""

NEG = """(worst quality, low quality:1.4), lowres, bad anatomy, bad hands, extra digits, missing fingers,
watermark, signature, text, jpeg artifacts, oversaturated, plastic skin, 3d render, cgi,
(overexposed:1.5), (blown out highlights:1.4),
(global color cast:1.3), (duotone:1.2), (monochrome:1.2), tinted whites,
yellow cast, green cast, (magenta cast:1.25), purple tint,
glow, light leak, hazy, washed out, flat lighting, (deformed face:1.2), cross-eyed, mature female, old"""

V3 = """She stands under a convenience store awning at night folding a receipt, wet hair on her cheek, cowboy shot.
""" + CHAR + """,
trench coat, white shirt, plaid skirt, holding paper, convenience store, storefront, glass door,
glowing sign, night, rain, wet street, reflection on wet ground, puddle, umbrella, (moonlit blue:1.05),
""" + STYLE

V4 = """She sits on the edge of a sofa in an oversized camel knit slipped off one shoulder, looking up from under her bangs, three-quarter body.
""" + CHAR + """,
camel knit sweater, off shoulder, sweater lift, black lace bra, bra visible, cleavage,
black pantyhose, high heels, sitting, crossed legs, hand on own knee, indoors, bookshelf,
houseplant, living room, small lamp on side table, dust motes in air, faint smile,
""" + STYLE

V5 = """She kneels on white bedding in a purple kimono pulled open down to the waist, brush raised in her right hand, dark ink strokes across her chest, grinning up at the camera, upper body.
solo, 1girl, nagasaki soyo, (blue eyes:1.25), long wavy brown hair, updo, hair ornament, white flower,
half-closed eyes, seductive smile, blush, heavy breathing, heart, floating heart,
large breasts, nipples, areola, cleavage, open clothes, kimono, purple kimono, off shoulder,
white lace panties, holding paintbrush, calligraphy, body writing, ink strokes on skin,
kneeling, indoors, white bedding, sheets, warm lamp on side,
""" + STYLE

V2 = """She leans her hip against the kitchen counter holding a mug with both hands, steam drifting across her chin, light through venetian blinds striping her sleeve.
""" + CHAR + """,
oversized knit sweater, off shoulder, bare shoulder, mug, holding cup, steam, kitchen, countertop,
venetian blinds, window, morning, striped shadow, small plant on sill, bread on plate,
""" + STYLE

CONFIGS = [("V2c_kitchen", V2), ("V3c_store", V3), ("V4c_sofa", V4), ("V5c_kimono", V5)]
SEED = 771122
W, H = 832, 1216
CKPT = "prefect-illustrious-v1.safetensors"

def build(text, prefix, seed, lora=0.9):
    return {
      "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}},
      "2": {"class_type": "CLIPSetLastLayer", "inputs": {"clip": ["1", 1], "stop_at_clip_layer": -2}},
      "3": {"class_type": "LoraLoader", "inputs": {"model": ["1", 0], "clip": ["2", 0],
            "lora_name": "soyo_illu_duongve.safetensors", "strength_model": lora, "strength_clip": lora}},
      "4": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": text}},
      "5": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": NEG}},
      "6": {"class_type": "EmptyLatentImage", "inputs": {"width": W, "height": H, "batch_size": 1}},
      "7": {"class_type": "KSampler", "inputs": {"model": ["3", 0], "positive": ["4", 0], "negative": ["5", 0],
            "latent_image": ["6", 0], "seed": seed, "steps": 30, "cfg": 4.5,
            "sampler_name": "dpmpp_2m", "scheduler": "karras", "denoise": 1.0}},
      "8": {"class_type": "LatentUpscaleBy", "inputs": {"samples": ["7", 0], "upscale_method": "nearest-exact", "scale_by": 1.4}},
      "9": {"class_type": "KSampler", "inputs": {"model": ["3", 0], "positive": ["4", 0], "negative": ["5", 0],
            "latent_image": ["8", 0], "seed": seed + 1, "steps": 14, "cfg": 4.5,
            "sampler_name": "dpmpp_2m", "scheduler": "karras", "denoise": 0.42}},
      "10": {"class_type": "VAEDecode", "inputs": {"samples": ["9", 0], "vae": ["1", 2]}},
      "11": {"class_type": "SaveImage", "inputs": {"images": ["10", 0], "filename_prefix": "v5_" + prefix}},
    }

jobs = []
for name, text in CONFIGS:
    t0 = time.time()
    r = post("/prompt", {"prompt": build(text, name, SEED)})
    jobs.append({"name": name, "pid": r.get("prompt_id"), "t0": t0})

results = []
for j in jobs:
    files = []
    for _ in range(200):
        time.sleep(1.5)
        try:
            h = get("/history/" + j["pid"], 15)
        except Exception:
            continue
        if j["pid"] in h:
            outs = (h[j["pid"]].get("outputs") or {}).get("11", {}).get("images", [])
            files = [os.path.join(OUT, o.get("subfolder", ""), o["filename"]) for o in outs]
            break
    results.append({"name": j["name"], "secs": round(time.time() - j["t0"], 1),
                    "file": files[0] if files else None})

grid = None
try:
    from PIL import Image, ImageDraw
    imgs = [(r["name"], Image.open(r["file"]).convert("RGB")) for r in results if r["file"] and os.path.exists(r["file"])]
    tw = 520
    thumbs = [(n, im.resize((tw, int(im.size[1] * tw / im.size[0])), Image.LANCZOS)) for n, im in imgs]
    th = max(t.size[1] for _, t in thumbs)
    canvas = Image.new("RGB", (tw * 2 + 12, th * 2 + 44), (22, 22, 26))
    d = ImageDraw.Draw(canvas)
    for i, (n, t) in enumerate(thumbs):
        x = (i % 2) * (tw + 12)
        y = (i // 2) * (th + 22) + 22
        canvas.paste(t, (x, y))
        d.text((x + 6, y - 17), n, fill=(238, 238, 244))
    gp = os.path.join(OUT, "ab_grid_v5.jpg")
    canvas.save(gp, "JPEG", quality=88)
    grid = {"path": gp, "size": canvas.size, "bytes": os.path.getsize(gp)}
except Exception as e:
    grid = {"error": str(e)[:200]}

print(json.dumps({"results": results, "grid": grid}, ensure_ascii=False, indent=1))
