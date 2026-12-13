import json, urllib.request, os

API = "http://127.0.0.1:8189"
LORA = "soyo_kohaku_v1-step00001600.safetensors"
CKPT = "kohaku-xl-epsilon-rev2.safetensors"

# Danbooru canonical 硬锚点（danbooru-tags CLI 已验证）
# nagasaki soyo(5529) / long_hair / wavy_hair / brown_hair / blue_eyes / tareme(39890) / pleated_skirt
CHAR = ("nagasaki soyo, 1girl, solo, long hair, wavy hair, (brown hair:1.45), "
        "blue eyes, (tareme:1.2), parted bangs, round face, short chin")

STYLE = ("fine lineart, flat coloring, soft gradient shading, layered iris gradient, "
         "detailed eyes, banded hair highlights, natural skin tone, "
         "neutral lighting, even lighting, (correct exposure:1.2)")

NEG = ("(worst quality, low quality:1.4), lowres, bad anatomy, bad hands, extra digits, "
       "missing fingers, watermark, signature, text, jpeg artifacts, oversaturated, "
       "plastic skin, 3d, cgi, (global color cast:1.4), (monochrome:1.3), (overexposed:1.5), "
       "tinted skin, (deformed face:1.2), cross-eyed, old, mature female, "
       "(blonde hair:1.2), (light brown hair:1.3), pale hair, ash blonde, (washed out colors:1.2)")

# 六个不同场景 —— 验证身份是否跨场景稳定
SCENES = [
    ("S1_classroom",
     "school uniform, grey blazer, white shirt, red necktie, pleated skirt, "
     "sitting at desk, classroom, chalkboard, window light, looking at viewer, upper body",
     832, 1216, 910001),
    ("S2_street",
     "casual clothes, white cardigan, denim skirt, standing, city street, "
     "shop signs, autumn, depth of field, cowboy shot, looking at viewer",
     832, 1216, 910002),
    ("S3_beach",
     "white bikini, beach, ocean, sunny, wet hair, sand, "
     "sitting on towel, looking at viewer, cowboy shot",
     832, 1216, 910003),
    ("S4_bedroom",
     "pajamas, lying on bed, pillow, blanket, morning light, "
     "reading book, relaxed, upper body, looking at viewer",
     832, 1216, 910004),
    ("S5_winter",
     "winter coat, scarf, mittens, snow, breath, "
     "standing, snowy street, evening, warm streetlight, upper body",
     832, 1216, 910005),
    ("S6_profile",
     "school uniform, grey blazer, side profile, looking away, "
     "profile, close-up, soft focus background, gentle expression",
     1216, 832, 910006),
]


def post(p, obj, t=240):
    req = urllib.request.Request(API + p, data=json.dumps(obj).encode(),
                                 headers={"content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=t) as r:
        return json.loads(r.read().decode())


def get(p, t=120):
    with urllib.request.urlopen(API + p, timeout=t) as r:
        return json.loads(r.read().decode())


def build(tag, scene, w, h, seed, strength=0.65):
    g = {}
    g["1"] = {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}}
    g["2"] = {"class_type": "VAELoader", "inputs": {"vae_name": "sdxl_vae.safetensors"}}
    g["10"] = {"class_type": "LoraLoader", "inputs": {
        "lora_name": LORA, "strength_model": strength, "strength_clip": strength,
        "model": ["1", 0], "clip": ["1", 1]}}
    g["3"] = {"class_type": "CLIPSetLastLayer", "inputs": {"stop_at_clip_layer": -2, "clip": ["10", 1]}}
    g["4"] = {"class_type": "CLIPTextEncode",
              "inputs": {"text": f"{CHAR}, {scene}, {STYLE}", "clip": ["3", 0]}}
    g["5"] = {"class_type": "CLIPTextEncode", "inputs": {"text": NEG, "clip": ["3", 0]}}
    g["6"] = {"class_type": "EmptyLatentImage", "inputs": {"width": w, "height": h, "batch_size": 1}}
    g["7"] = {"class_type": "KSampler", "inputs": {
        "seed": seed, "steps": 28, "cfg": 5.5, "sampler_name": "euler_ancestral",
        "scheduler": "karras", "denoise": 1.0, "model": ["10", 0],
        "positive": ["4", 0], "negative": ["5", 0], "latent_image": ["6", 0]}}
    g["8"] = {"class_type": "VAEDecode", "inputs": {"samples": ["7", 0], "vae": ["2", 0]}}
    g["9"] = {"class_type": "SaveImage", "inputs": {"filename_prefix": "v2_" + tag, "images": ["8", 0]}}
    return g


os.makedirs("/workload/inference/outputs", exist_ok=True)

avail_ck = get("/object_info/CheckpointLoaderSimple")["CheckpointLoaderSimple"]["input"]["required"]["ckpt_name"][0]
avail_lo = get("/object_info/LoraLoader")["LoraLoader"]["input"]["required"]["lora_name"][0]
report = {"ckpt_has_kohaku": any("kohaku-xl-epsilon-rev2" in a for a in avail_ck),
          "lora_has_soyo": any("soyo_kohaku_v1-step00001600" in a for a in avail_lo)}

if not (report["ckpt_has_kohaku"] and report["lora_has_soyo"]):
    report["ckpt_list"] = [a for a in avail_ck if a.endswith(".safetensors")][:10]
    report["lora_list"] = [a for a in avail_lo if a.endswith(".safetensors")][:10]
    print(json.dumps(report, ensure_ascii=False, indent=1))
else:
    jobs = []
    for tag, scene, w, h, seed in SCENES:
        try:
            r = post("/prompt", {"prompt": build(tag, scene, w, h, seed)})
            jobs.append({"tag": tag, "pid": r.get("prompt_id")})
        except Exception as e:
            jobs.append({"tag": tag, "err": str(e)[:250]})
    report["jobs"] = jobs
    print(json.dumps(report, ensure_ascii=False, indent=1))
