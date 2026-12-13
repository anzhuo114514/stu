import json, os, urllib.request

API = "http://127.0.0.1:8189"
LORA = "soyo_kohaku_v1-step00001600.safetensors"
CKPT = "kohaku-xl-epsilon-rev2.safetensors"

CHAR = ("nagasaki soyo, 1girl, solo, long hair, wavy hair, (brown hair:1.45), "
        "blue eyes, (tareme:1.2), parted bangs, round face, short chin")

STYLE = ("fine lineart, flat coloring, soft gradient shading, layered iris gradient, "
         "detailed eyes, banded hair highlights, natural skin tone, "
         "neutral lighting, even lighting, (correct exposure:1.2)")

# 注意：故意不加开衫压制词，测 clip 单独能不能压住
NEG = ("(worst quality, low quality:1.4), lowres, bad anatomy, bad hands, extra digits, "
       "missing fingers, watermark, signature, text, jpeg artifacts, oversaturated, "
       "plastic skin, 3d, cgi, (global color cast:1.4), (monochrome:1.3), (overexposed:1.5), "
       "tinted skin, (deformed face:1.2), cross-eyed, old, mature female, "
       "(blonde hair:1.2), (light brown hair:1.3), pale hair, ash blonde, (washed out colors:1.2)")

UNI = ("(haneoka girls' high school uniform:1.5), (grey blazer:1.5), white shirt, "
       "(red necktie:1.35), navy pleated skirt, gold buttons")

SCENE = "sitting at desk, classroom, chalkboard, window light, looking at viewer, upper body"

# (tag, strength_model, strength_clip)
PLAN = [
    ("C1_m65_c65", 0.65, 0.65),   # 基线（已知会出米色开衫）
    ("C2_m65_c40", 0.65, 0.40),
    ("C3_m65_c20", 0.65, 0.20),
    ("C4_m80_c40", 0.80, 0.40),
    ("C5_m80_c20", 0.80, 0.20),
    ("C6_m100_c30", 1.00, 0.30),
]


def post(p, obj, t=240):
    req = urllib.request.Request(API + p, data=json.dumps(obj).encode(),
                                 headers={"content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=t) as r:
        return json.loads(r.read().decode())


def get(p, t=60):
    with urllib.request.urlopen(API + p, timeout=t) as r:
        return json.loads(r.read().decode())


def build(tag, sm, sc, seed=920001):
    g = {}
    g["1"] = {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}}
    g["2"] = {"class_type": "VAELoader", "inputs": {"vae_name": "sdxl_vae.safetensors"}}
    g["10"] = {"class_type": "LoraLoader", "inputs": {
        "lora_name": LORA, "strength_model": sm, "strength_clip": sc,
        "model": ["1", 0], "clip": ["1", 1]}}
    g["3"] = {"class_type": "CLIPSetLastLayer", "inputs": {"stop_at_clip_layer": -2, "clip": ["10", 1]}}
    g["4"] = {"class_type": "CLIPTextEncode",
              "inputs": {"text": f"{CHAR}, {UNI}, {SCENE}, {STYLE}", "clip": ["3", 0]}}
    g["5"] = {"class_type": "CLIPTextEncode", "inputs": {"text": NEG, "clip": ["3", 0]}}
    g["6"] = {"class_type": "EmptyLatentImage", "inputs": {"width": 832, "height": 1216, "batch_size": 1}}
    g["7"] = {"class_type": "KSampler", "inputs": {
        "seed": seed, "steps": 28, "cfg": 5.5, "sampler_name": "euler_ancestral",
        "scheduler": "karras", "denoise": 1.0, "model": ["10", 0],
        "positive": ["4", 0], "negative": ["5", 0], "latent_image": ["6", 0]}}
    g["8"] = {"class_type": "VAEDecode", "inputs": {"samples": ["7", 0], "vae": ["2", 0]}}
    g["9"] = {"class_type": "SaveImage", "inputs": {"filename_prefix": "cc_" + tag, "images": ["8", 0]}}
    return g


rep = {}
avail = get("/object_info/LoraLoader")["LoraLoader"]["input"]["required"]["lora_name"][0]
rep["lora_found"] = any("soyo_kohaku_v1" in a for a in avail)
if not rep["lora_found"]:
    rep["avail"] = avail[:20]
    print(json.dumps(rep, ensure_ascii=False, indent=1))
else:
    jobs = []
    for tag, sm, sc in PLAN:
        try:
            r = post("/prompt", {"prompt": build(tag, sm, sc)})
            jobs.append({"tag": tag, "sm": sm, "sc": sc, "pid": r.get("prompt_id")})
        except Exception as e:
            jobs.append({"tag": tag, "err": str(e)[:200]})
    rep["jobs"] = jobs
    print(json.dumps(rep, ensure_ascii=False, indent=1))
