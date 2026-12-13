import json, urllib.request, os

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

# 校服方案 A：加权加强
UNI_STRONG = ("(haneoka girls' high school uniform:1.5), (grey blazer:1.5), white shirt, "
              "(red necktie:1.35), navy pleated skirt, gold buttons")
# 校服方案 B：拆成 Danbooru 通用组合
UNI_GENERIC = ("school uniform, (grey blazer:1.45), (navy blazer:1.2), white shirt, red necktie, "
               "navy pleated skirt, blazer, formal clothes")

SCENE = "sitting at desk, classroom, chalkboard, window light, looking at viewer, upper body"

# 米色/开衫压制
NEG_UNI = NEG_BASE + (", (beige cardigan:1.3), (cream cardigan:1.3), (tan cardigan:1.25), "
                      "cardigan, sweater, brown clothes, (beige uniform:1.3)")

PLAN = [
    ("U0_nolo",  0.0,  UNI_STRONG,  NEG_BASE,  911001),
    ("U1_s50",   0.50, UNI_STRONG,  NEG_UNI,   911002),
    ("U2_s65A",  0.65, UNI_STRONG,  NEG_UNI,   911003),
    ("U3_s65B",  0.65, UNI_GENERIC, NEG_UNI,   911004),
    ("U4_s75A",  0.75, UNI_STRONG,  NEG_UNI,   911005),
    ("U5_s55B",  0.55, UNI_GENERIC, NEG_UNI,   911006),
]


def post(p, obj, t=240):
    req = urllib.request.Request(API + p, data=json.dumps(obj).encode(),
                                 headers={"content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=t) as r:
        return json.loads(r.read().decode())


def build(tag, strength, uni, neg, seed):
    g = {}
    g["1"] = {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}}
    g["2"] = {"class_type": "VAELoader", "inputs": {"vae_name": "sdxl_vae.safetensors"}}
    if strength > 0:
        g["10"] = {"class_type": "LoraLoader", "inputs": {
            "lora_name": LORA, "strength_model": strength, "strength_clip": strength,
            "model": ["1", 0], "clip": ["1", 1]}}
        clip_src, model_src = ["10", 1], ["10", 0]
    else:
        clip_src, model_src = ["1", 1], ["1", 0]
    g["3"] = {"class_type": "CLIPSetLastLayer", "inputs": {"stop_at_clip_layer": -2, "clip": clip_src}}
    g["4"] = {"class_type": "CLIPTextEncode",
              "inputs": {"text": f"{CHAR}, {uni}, {SCENE}, {STYLE}", "clip": ["3", 0]}}
    g["5"] = {"class_type": "CLIPTextEncode", "inputs": {"text": neg, "clip": ["3", 0]}}
    g["6"] = {"class_type": "EmptyLatentImage", "inputs": {"width": 832, "height": 1216, "batch_size": 1}}
    g["7"] = {"class_type": "KSampler", "inputs": {
        "seed": seed, "steps": 28, "cfg": 5.5, "sampler_name": "euler_ancestral",
        "scheduler": "karras", "denoise": 1.0, "model": model_src,
        "positive": ["4", 0], "negative": ["5", 0], "latent_image": ["6", 0]}}
    g["8"] = {"class_type": "VAEDecode", "inputs": {"samples": ["7", 0], "vae": ["2", 0]}}
    g["9"] = {"class_type": "SaveImage", "inputs": {"filename_prefix": "u_" + tag, "images": ["8", 0]}}
    return g


jobs = []
for tag, s, uni, neg, seed in PLAN:
    try:
        r = post("/prompt", {"prompt": build(tag, s, uni, neg, seed)})
        jobs.append({"tag": tag, "s": s, "pid": r.get("prompt_id")})
    except Exception as e:
        jobs.append({"tag": tag, "err": str(e)[:250]})
print(json.dumps(jobs, ensure_ascii=False, indent=1))
