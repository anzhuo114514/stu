import json
import subprocess
import urllib.request

API = "http://127.0.0.1:8189"
CKPT = "prefect-illustrious-v1.safetensors"

CHAR = ("solo, 1girl, nagasaki soyo, (blue eyes:1.25), long wavy brown hair, parted bangs, "
        "soft round face, gentle smile, half-closed eyes, upper body, looking at viewer")
STYLE = ("painterly rendering, soft airbrush gradient, delicate lineart, smooth detailed skin, "
         "subsurface scattering, glossy lips, soft blush, (natural skin tone:1.15), "
         "(overcast soft light:1.2), neutral white balance, shallow depth of field, "
         "(out of focus background:1.2), balanced exposure, subtle rim light, gentle fill light")
SCENE = "indoors, cafe, quiet cafe, afternoon, by window, window seat, white blouse, cardigan, wooden table"
NEG = ("monochrome, grayscale, color cast, overexposed, blown highlights, plastic skin, "
       "(worst quality, low quality:1.4), bad anatomy, bad hands, extra digits, "
       "watermark, signature, text, jpeg artifacts, 3d, cgi, (-1.5::flat_color::), "
       "(-1::artist collaboration::)")


def post(p, obj, t=300):
    req = urllib.request.Request(API + p, data=json.dumps(obj).encode(),
                                 headers={"content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=t) as r:
        return json.loads(r.read().decode())


def build(tag, lora, lora_w, hires, seed, sampler="dpmpp_2m", cfg=4.5, steps=30):
    g = {}
    g["1"] = {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}}
    g["2"] = {"class_type": "VAELoader", "inputs": {"vae_name": "sdxl_vae.safetensors"}}

    if lora:
        g["10"] = {"class_type": "LoraLoader", "inputs": {
            "lora_name": lora, "strength_model": lora_w, "strength_clip": lora_w,
            "model": ["1", 0], "clip": ["1", 1]}}
        clip_src, model_src = ["10", 1], ["10", 0]
    else:
        clip_src, model_src = ["1", 1], ["1", 0]

    g["3"] = {"class_type": "CLIPSetLastLayer", "inputs": {"stop_at_clip_layer": -2, "clip": clip_src}}
    g["4"] = {"class_type": "CLIPTextEncode",
              "inputs": {"text": f"{CHAR}, {SCENE}, {STYLE}", "clip": ["3", 0]}}
    g["5"] = {"class_type": "CLIPTextEncode", "inputs": {"text": NEG, "clip": ["3", 0]}}
    g["6"] = {"class_type": "EmptyLatentImage", "inputs": {"width": 832, "height": 1216, "batch_size": 1}}
    g["7"] = {"class_type": "KSampler", "inputs": {
        "seed": seed, "steps": steps, "cfg": cfg, "sampler_name": sampler,
        "scheduler": "karras", "denoise": 1.0, "model": model_src,
        "positive": ["4", 0], "negative": ["5", 0], "latent_image": ["6", 0]}}

    if hires:
        g["11"] = {"class_type": "LatentUpscaleBy",
                   "inputs": {"upscale_method": "nearest-exact", "scale_by": 1.4, "samples": ["7", 0]}}
        g["12"] = {"class_type": "KSampler", "inputs": {
            "seed": seed, "steps": 14, "cfg": cfg, "sampler_name": sampler,
            "scheduler": "karras", "denoise": 0.42, "model": model_src,
            "positive": ["4", 0], "negative": ["5", 0], "latent_image": ["11", 0]}}
        src = ["12", 0]
    else:
        src = ["7", 0]

    g["8"] = {"class_type": "VAEDecode", "inputs": {"samples": src, "vae": ["2", 0]}}
    g["9"] = {"class_type": "SaveImage", "inputs": {"filename_prefix": "pf_" + tag, "images": ["8", 0]}}
    return g


jobs = []
plan = [
    ("nolo_hires", None, 0, True, 950001),
    ("nolo_plain", None, 0, False, 950002),
]
for tag, lora, w, hires, seed in plan:
    try:
        r = post("/prompt", {"prompt": build(tag, lora, w, hires, seed)})
        jobs.append({"tag": tag, "pid": r.get("prompt_id")})
    except Exception as e:
        jobs.append({"tag": tag, "err": str(e)[:200]})
print(json.dumps(jobs, ensure_ascii=False, indent=1))
