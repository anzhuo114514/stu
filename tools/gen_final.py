import json
import urllib.request

API = "http://127.0.0.1:8189"
CKPT = "prefect-illustrious-v1.safetensors"
LORA = "soyo_illu_top.safetensors"

CHAR = ("solo, 1girl, nagasaki soyo, (blue eyes:1.25), long wavy brown hair, parted bangs, "
        "soft round face, gentle smile, half-closed eyes")

STYLE = ("painterly rendering, soft airbrush gradient, delicate lineart, smooth detailed skin, "
         "subsurface scattering, glossy lips, soft blush, (natural skin tone:1.15), "
         "(overcast soft light:1.2), neutral white balance, shallow depth of field, "
         "(out of focus background:1.2), balanced exposure, subtle rim light, gentle fill light")

NEG = ("monochrome, grayscale, color cast, overexposed, blown highlights, plastic skin, "
       "(worst quality, low quality:1.4), bad anatomy, bad hands, extra digits, "
       "watermark, signature, text, jpeg artifacts, 3d, cgi, "
       "(-1.5::flat_color::), (-1::artist collaboration::)")

# 场景：(tag, 服装+场景, 画幅, seed)
SCENES = [
    ("01_uniform", "school uniform, (grey blazer:1.4), white shirt, red necktie, pleated skirt, "
                   "sitting at desk, classroom, chalkboard, window light, upper body, looking at viewer",
     832, 1216, 960001),
    ("02_cafe", "white blouse, (beige cardigan:1.3), sitting by window, cafe interior, "
                "wooden table, latte, afternoon, upper body, looking at viewer",
     832, 1216, 960002),
    ("03_beach", "white bikini, beach, ocean, sunny day, wet hair, sand, seaside, "
                 "cowboy shot, looking at viewer",
     832, 1216, 960003),
    ("04_winter", "winter coat, scarf, mittens, snowy street, evening, warm streetlight, "
                  "breath, upper body, looking at viewer",
     832, 1216, 960004),
    ("05_bedroom", "pajamas, lying on bed, pillow, blanket, morning light, reading book, "
                   "relaxed, upper body, looking at viewer",
     832, 1216, 960005),
    ("06_profile", "school uniform, side profile, looking away, close-up, "
                   "gentle expression, soft focus background",
     1216, 832, 960006),
    ("07_night", "casual clothes, black jacket, night city, neon signs, rain, "
                 "umbrella, cinematic, upper body",
     832, 1216, 960007),
    ("08_yukata", "yukata, obi, summer festival, lanterns, night, crowd bokeh, "
                  "holding candy apple, upper body, looking at viewer",
     832, 1216, 960008),
]


def post(p, obj, t=300):
    req = urllib.request.Request(API + p, data=json.dumps(obj).encode(),
                                 headers={"content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=t) as r:
        return json.loads(r.read().decode())


def build(tag, scene, w, h, seed, lora_w=0.8):
    g = {}
    g["1"] = {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}}
    g["2"] = {"class_type": "VAELoader", "inputs": {"vae_name": "sdxl_vae.safetensors"}}
    g["10"] = {"class_type": "LoraLoader", "inputs": {
        "lora_name": LORA, "strength_model": lora_w, "strength_clip": lora_w,
        "model": ["1", 0], "clip": ["1", 1]}}
    g["3"] = {"class_type": "CLIPSetLastLayer", "inputs": {"stop_at_clip_layer": -2, "clip": ["10", 1]}}
    g["4"] = {"class_type": "CLIPTextEncode",
              "inputs": {"text": f"{CHAR}, {scene}, {STYLE}", "clip": ["3", 0]}}
    g["5"] = {"class_type": "CLIPTextEncode", "inputs": {"text": NEG, "clip": ["3", 0]}}
    g["6"] = {"class_type": "EmptyLatentImage", "inputs": {"width": w, "height": h, "batch_size": 1}}
    g["7"] = {"class_type": "KSampler", "inputs": {
        "seed": seed, "steps": 30, "cfg": 4.5, "sampler_name": "dpmpp_2m",
        "scheduler": "karras", "denoise": 1.0, "model": ["10", 0],
        "positive": ["4", 0], "negative": ["5", 0], "latent_image": ["6", 0]}}
    g["11"] = {"class_type": "LatentUpscaleBy",
               "inputs": {"upscale_method": "nearest-exact", "scale_by": 1.4, "samples": ["7", 0]}}
    g["12"] = {"class_type": "KSampler", "inputs": {
        "seed": seed, "steps": 14, "cfg": 4.5, "sampler_name": "dpmpp_2m",
        "scheduler": "karras", "denoise": 0.42, "model": ["10", 0],
        "positive": ["4", 0], "negative": ["5", 0], "latent_image": ["11", 0]}}
    g["8"] = {"class_type": "VAEDecode", "inputs": {"samples": ["12", 0], "vae": ["2", 0]}}
    g["9"] = {"class_type": "SaveImage", "inputs": {"filename_prefix": "fin_" + tag, "images": ["8", 0]}}
    return g


jobs = []
for tag, scene, w, h, seed in SCENES:
    try:
        r = post("/prompt", {"prompt": build(tag, scene, w, h, seed)})
        jobs.append({"tag": tag, "pid": r.get("prompt_id")})
    except Exception as e:
        jobs.append({"tag": tag, "err": str(e)[:200]})
print(json.dumps(jobs, ensure_ascii=False, indent=1))
