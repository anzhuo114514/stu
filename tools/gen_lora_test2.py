import json, urllib.request

API = "http://127.0.0.1:8188"

def post(p, obj, t=180):
    req = urllib.request.Request(API + p, data=json.dumps(obj).encode(),
                                 headers={"content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=t) as r:
        return json.loads(r.read().decode())

def get(p, t=120):
    with urllib.request.urlopen(API + p, timeout=t) as r:
        return json.loads(r.read().decode())

BASE_HEAD = """masterpiece, best quality, nagasaki soyo, 1girl, solo, {hair}, long hair,
parted bangs, (blue drooping eyes:1.2), gentle smile, looking at viewer,
(haneoka girls' high school uniform:1.2), (grey blazer:1.25), white shirt, red necktie,
upper body, (cafe interior:1.15), window light, holding cup, saucer, steam,
fine lineart, flat coloring, soft gradient shading, detailed eyes, layered iris gradient,
round face, short chin, soft skin highlights, banded hair highlights,
neutral lighting, even lighting, (correct exposure:1.2), natural skin tone"""

NEG_A = """(worst quality, low quality:1.4), lowres, bad anatomy, bad hands, extra digits,
missing fingers, watermark, signature, text, jpeg artifacts, oversaturated, plastic skin,
3d, cgi, (global color cast:1.4), (monochrome:1.3), (overexposed:1.5), tinted skin,
(deformed face:1.2), cross-eyed, old, mature female"""

NEG_B = NEG_A + """, (blonde hair:1.2), (light brown hair:1.3), pale hair, ash blonde,
(washed out colors:1.2)"""

HAIR_PUSH = "(brown hair:1.45), chestnut brown hair, (wavy hair:1.25), side braid"

def build(tag, strength, hair, neg):
    w = {}
    w["1"] = {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "kohaku-xl-epsilon-rev2.safetensors"}}
    w["2"] = {"class_type": "VAELoader", "inputs": {"vae_name": "sdxl_vae.safetensors"}}
    w["10"] = {"class_type": "LoraLoader", "inputs": {"lora_name": "soyo_kohaku_v1-step00001600.safetensors",
                                                      "strength_model": strength, "strength_clip": strength,
                                                      "model": ["1", 0], "clip": ["1", 1]}}
    w["3"] = {"class_type": "CLIPSetLastLayer", "inputs": {"stop_at_clip_layer": -2, "clip": ["10", 1]}}
    w["4"] = {"class_type": "CLIPTextEncode", "inputs": {"text": BASE_HEAD.format(hair=hair), "clip": ["3", 0]}}
    w["5"] = {"class_type": "CLIPTextEncode", "inputs": {"text": neg, "clip": ["3", 0]}}
    w["6"] = {"class_type": "EmptyLatentImage", "inputs": {"width": 832, "height": 1216, "batch_size": 1}}
    w["7"] = {"class_type": "KSampler", "inputs": {
        "seed": 777001, "steps": 28, "cfg": 5.5, "sampler_name": "euler_ancestral",
        "scheduler": "karras", "denoise": 1.0, "model": ["10", 0],
        "positive": ["4", 0], "negative": ["5", 0], "latent_image": ["6", 0]}}
    w["8"] = {"class_type": "VAEDecode", "inputs": {"samples": ["7", 0], "vae": ["2", 0]}}
    w["9"] = {"class_type": "SaveImage", "inputs": {"filename_prefix": "n_" + tag, "images": ["8", 0]}}
    return w

avail = get("/object_info/LoraLoader")["LoraLoader"]["input"]["required"]["lora_name"][0]
if not any("soyo_kohaku_v1" in a for a in avail):
    print(json.dumps({"err": "lora not scanned", "avail": avail[:30]}, ensure_ascii=False))
else:
    plan = [
        ("N01_s55_negb", 0.55, HAIR_PUSH, NEG_B),
        ("N02_s65_negb", 0.65, HAIR_PUSH, NEG_B),
        ("N03_s75_negb", 0.75, HAIR_PUSH, NEG_B),
        ("N04_s65_nega", 0.65, HAIR_PUSH, NEG_A),
        ("N05_s70_negb", 0.70, HAIR_PUSH, NEG_B),
    ]
    jobs = []
    for tag, s, hair, neg in plan:
        try:
            r = post("/prompt", {"prompt": build(tag, s, hair, neg)})
            jobs.append({"tag": tag, "s": s, "pid": r.get("prompt_id")})
        except Exception as e:
            jobs.append({"tag": tag, "err": str(e)[:200]})
    print(json.dumps(jobs, ensure_ascii=False, indent=1))
