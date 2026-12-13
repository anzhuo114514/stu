import json, urllib.request

API = "http://127.0.0.1:8189"
LORA = "soyo_kohaku_v1-step00001600.safetensors"
CKPT = "kohaku-xl-epsilon-rev2.safetensors"

CHAR = ("nagasaki soyo, 1girl, solo, long hair, wavy hair, (brown hair:1.45), "
        "blue eyes, (tareme:1.2), parted bangs, round face, short chin")
STYLE = ("fine lineart, flat coloring, soft gradient shading, layered iris gradient, "
         "detailed eyes, banded hair highlights, natural skin tone, "
         "neutral lighting, even lighting, (correct exposure:1.2)")

NEG_BASE = ("(worst quality, low quality:1.4), lowres, bad anatomy, bad hands, extra digits, "
            "missing fingers, watermark, signature, text, jpeg artifacts, oversaturated, "
            "plastic skin, 3d, cgi, (global color cast:1.4), (monochrome:1.3), (overexposed:1.5), "
            "tinted skin, (deformed face:1.2), cross-eyed, old, mature female, "
            "(blonde hair:1.2), (light brown hair:1.3), pale hair, ash blonde, (washed out colors:1.2)")
NEG_CARD = NEG_BASE + (", (beige cardigan:1.3), (cream cardigan:1.3), (tan cardigan:1.25), "
                       "cardigan, sweater, brown clothes, (beige uniform:1.3)")

UNI = ("(haneoka girls' high school uniform:1.5), (grey blazer:1.5), white shirt, "
       "(red necktie:1.35), navy pleated skirt, gold buttons")
SCENE = "sitting at desk, classroom, chalkboard, window light, looking at viewer, upper body"

# 用原来出问题的场景种子 910001，正反对照 + 多个种子看随机性
PLAN = [
    # (tag, seed, neg)
    ("Z1_s910001_noCardNeg", 910001, NEG_BASE),
    ("Z2_s910001_withCardNeg", 910001, NEG_CARD),
    ("Z3_s910002_noCardNeg", 910002, NEG_BASE),
    ("Z4_s910002_withCardNeg", 910002, NEG_CARD),
    ("Z5_s910003_noCardNeg", 910003, NEG_BASE),
    ("Z6_s910003_withCardNeg", 910003, NEG_CARD),
    ("Z7_s910004_noCardNeg", 910004, NEG_BASE),
    ("Z8_s910004_withCardNeg", 910004, NEG_CARD),
]


def post(p, obj, t=240):
    req = urllib.request.Request(API + p, data=json.dumps(obj).encode(),
                                 headers={"content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=t) as r:
        return json.loads(r.read().decode())


def build(tag, seed, neg, sm=0.65, sc=0.65):
    g = {}
    g["1"] = {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}}
    g["2"] = {"class_type": "VAELoader", "inputs": {"vae_name": "sdxl_vae.safetensors"}}
    g["10"] = {"class_type": "LoraLoader", "inputs": {
        "lora_name": LORA, "strength_model": sm, "strength_clip": sc,
        "model": ["1", 0], "clip": ["1", 1]}}
    g["3"] = {"class_type": "CLIPSetLastLayer", "inputs": {"stop_at_clip_layer": -2, "clip": ["10", 1]}}
    g["4"] = {"class_type": "CLIPTextEncode",
              "inputs": {"text": f"{CHAR}, {UNI}, {SCENE}, {STYLE}", "clip": ["3", 0]}}
    g["5"] = {"class_type": "CLIPTextEncode", "inputs": {"text": neg, "clip": ["3", 0]}}
    g["6"] = {"class_type": "EmptyLatentImage", "inputs": {"width": 832, "height": 1216, "batch_size": 1}}
    g["7"] = {"class_type": "KSampler", "inputs": {
        "seed": seed, "steps": 28, "cfg": 5.5, "sampler_name": "euler_ancestral",
        "scheduler": "karras", "denoise": 1.0, "model": ["10", 0],
        "positive": ["4", 0], "negative": ["5", 0], "latent_image": ["6", 0]}}
    g["8"] = {"class_type": "VAEDecode", "inputs": {"samples": ["7", 0], "vae": ["2", 0]}}
    g["9"] = {"class_type": "SaveImage", "inputs": {"filename_prefix": "zz_" + tag, "images": ["8", 0]}}
    return g


jobs = []
for tag, seed, neg in PLAN:
    try:
        r = post("/prompt", {"prompt": build(tag, seed, neg)})
        jobs.append({"tag": tag, "seed": seed, "pid": r.get("prompt_id")})
    except Exception as e:
        jobs.append({"tag": tag, "err": str(e)[:200]})
print(json.dumps(jobs, ensure_ascii=False, indent=1))
