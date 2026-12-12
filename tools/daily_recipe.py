import json, os, time, urllib.request

# 素世日常向配方 —— 固定配方，只换场景。
# 用法：往 /tmp/scene.txt 写场景名（kitchen/sofa/ginkgo/store/reading/kimono），跑本脚本。
API = "http://127.0.0.1:8188"
OUT = "/workload/inference/outputs"
CKPT = "prefect-illustrious-v1.safetensors"
LORA = "soyo_illu_duongse.safetensors".replace("duongse", "duongve")
SEED_BASE = int(os.environ.get("SEED_BASE", "771122"))

# —— 配色锚点：overcast soft light 是这套配方的命门，去掉就整张染成单色 ——
STYLE = """painterly rendering, soft airbrush gradient, delicate lineart,
smooth detailed skin, subsurface scattering, glossy lips, soft blush, (natural skin tone:1.15),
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
paint splatter, paint stains on skin, ink blotches, random spots, glow, light leak, hazy, washed out,
(deformed face:1.2), cross-eyed, mature female, old"""

SCENES = {
  "kitchen": """She leans her hip against the kitchen counter holding a mug with both hands, steam drifting across her chin, light through venetian blinds striping her sleeve.
oversized knit sweater, off shoulder, bare shoulder, mug, holding cup, steam, kitchen, countertop,
venetian blinds, window, morning, striped shadow, small plant on sill, bread on plate,""",

  "sofa": """She sits on the edge of a sofa in an oversized camel knit slipped off one shoulder, looking up from under her bangs, three-quarter body.
camel knit sweater, off shoulder, sweater lift, black lace bra, bra visible, cleavage,
black pantyhose, high heels, sitting, crossed legs, hand on own knee, indoors, bookshelf,
houseplant, living room, small lamp on side table, dust motes in air, faint smile,""",

  "ginkgo": """She sits on sunlit stone steps under a ginkgo canopy, chin propped on both hands, looking up at the camera with a soft closed-mouth smile.
beret, white shirt, puff short sleeves, ruffle collar, beige skirt, white socks, loafers,
sitting, knees together, hands on own face, head tilt, stone stairs, fallen leaves, ginkgo tree,
dappled shadow, autumn,""",

  "store": """She stands under a convenience store awning at night folding a receipt, wet hair on her cheek, cowboy shot.
trench coat, white shirt, plaid skirt, holding paper, convenience store, storefront, glass door,
glowing sign, night, rain, wet street, reflection on wet ground, puddle, umbrella,""",

  "reading": """She lies on her stomach on a bed reading a paperback, one leg bent up behind her, looking at the camera over the top of the book.
casual shirt, shorts, bare legs, lying, on stomach, holding book, open book, bed, white sheets,
pillow, bedroom, window light, curtain, potted plant,""",

  "kimono": """She kneels on white bedding in a purple kimono pulled open down to the waist, brush raised in her right hand, dark ink strokes across her chest, grinning up at the camera, upper body.
half-closed eyes, seductive smile, blush, heavy breathing, heart, floating heart,
large breasts, nipples, areola, cleavage, open clothes, kimono, purple kimono, off shoulder,
white lace panties, holding paintbrush, calligraphy, body writing, ink strokes on skin,
kneeling, indoors, white bedding, sheets, lamp on side, hair ornament, white flower,""",
}

def get(p, t=20):
    with urllib.request.urlopen(API + p, timeout=t) as r:
        return json.loads(r.read().decode())

def post(p, obj, t=60):
    req = urllib.request.Request(API + p, data=json.dumps(obj).encode(),
                                 headers={"content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=t) as r:
        return json.loads(r.read().decode())

def build(name, seed, lora=0.9, w=832, h=1216):
    text = SCENES[name] + "\n" + CHAR + ",\n" + STYLE
    return {
      "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}},
      "2": {"class_type": "CLIPSetLastLayer", "inputs": {"clip": ["1", 1], "stop_at_clip_layer": -2}},
      "3": {"class_type": "LoraLoader", "inputs": {"model": ["1", 0], "clip": ["2", 0],
            "lora_name": LORA, "strength_model": lora, "strength_clip": lora}},
      "4": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": text}},
      "5": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": NEG}},
      "6": {"class_type": "EmptyLatentImage", "inputs": {"width": w, "height": h, "batch_size": 1}},
      "7": {"class_type": "KSampler", "inputs": {"model": ["3", 0], "positive": ["4", 0], "negative": ["5", 0],
            "latent_image": ["6", 0], "seed": seed, "steps": 30, "cfg": 4.5,
            "sampler_name": "dpmpp_2m", "scheduler": "karras", "denoise": 1.0}},
      "8": {"class_type": "LatentUpscaleBy", "inputs": {"samples": ["7", 0], "upscale_method": "nearest-exact", "scale_by": 1.4}},
      "9": {"class_type": "KSampler", "inputs": {"model": ["3", 0], "positive": ["4", 0], "negative": ["5", 0],
            "latent_image": ["8", 0], "seed": seed + 1, "steps": 14, "cfg": 4.5,
            "sampler_name": "dpmpp_2m", "scheduler": "karras", "denoise": 0.42}},
      "10": {"class_type": "VAEDecode", "inputs": {"samples": ["9", 0], "vae": ["1", 2]}},
      "11": {"class_type": "SaveImage", "inputs": {"images": ["10", 0],
             "filename_prefix": "soyo_" + name + "_" + str(seed)}},
    }

scene = open("/tmp/scene.txt").read().strip().split()[0] if os.path.exists("/tmp/scene.txt") else "kitchen"
count = 2
if scene not in SCENES:
    print(json.dumps({"error": "unknown scene", "have": sorted(SCENES)}))
    raise SystemExit

jobs = []
for k in range(count):
    seed = SEED_BASE + k * 977
    t0 = time.time()
    r = post("/prompt", {"prompt": build(scene, seed)})
    jobs.append({"seed": seed, "pid": r.get("prompt_id"), "t0": t0})

res = []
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
    res.append({"seed": j["seed"], "secs": round(time.time() - j["t0"], 1),
                "file": files[0] if files else None})

print(json.dumps({"scene": scene, "results": res}, ensure_ascii=False, indent=1))
