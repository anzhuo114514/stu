import json, os, subprocess, urllib.request

API = "http://127.0.0.1:8189"
M = "/workload/ComfyUI/models"

def sh(c, t=30):
    p = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=t)
    return (p.stdout + p.stderr).strip()[:600]

def post(p, obj, t=300):
    req = urllib.request.Request(API + p, data=json.dumps(obj).encode(),
                                 headers={"content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=t) as r:
        return json.loads(r.read().decode())

def get(p, t=60):
    with urllib.request.urlopen(API + p, timeout=t) as r:
        return json.loads(r.read().decode())

out = {}
LORA = "soyo_illu_top.safetensors"
LP = f"{M}/loras/{LORA}"
out["lora_size"] = os.path.getsize(LP) if os.path.isfile(LP) else 0

# 后台下 prefect
CK = f"{M}/checkpoints/prefect-illustrious-v1.safetensors"
if not (os.path.isfile(CK) and os.path.getsize(CK) > 6_900_000_000):
    sh(f"nohup curl -sL -C - --retry 6 -o '{CK}' "
       f"'https://huggingface.co/goofyai/Prefect_illustrious/resolve/main/prefect_illustrious_xl_v1.fp16.safetensors' "
       f"> /workload/dl_pf.log 2>&1 &")
    out["prefect"] = "started"

# 立刻用 kohaku 出一张验证 LoRA 能不能加载
CHAR = ("solo, 1girl, nagasaki soyo, (blue eyes:1.25), long wavy brown hair, parted bangs, "
        "soft round face, gentle smile, half-closed eyes, upper body, looking at viewer")
STYLE = ("painterly rendering, soft airbrush gradient, delicate lineart, smooth detailed skin, "
         "subsurface scattering, glossy lips, soft blush, (natural skin tone:1.15), "
         "(overcast soft light:1.2), neutral white balance, shallow depth of field, "
         "(out of focus background:1.2), balanced exposure, subtle rim light")
SCENE = "indoors, cafe, quiet cafe, afternoon, by window, window seat, white blouse, cardigan, wooden table"
NEG = ("monochrome, grayscale, color cast, overexposed, blown highlights, plastic skin, "
       "(worst quality, low quality:1.4), bad anatomy, bad hands, extra digits, "
       "watermark, signature, text, jpeg artifacts, 3d, cgi, (-1.5::flat_color::)")

def build(tag, ckpt, lora_w=0.8, hires=False, seed=940001):
    g = {}
    g["1"] = {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": ckpt}}
    g["2"] = {"class_type": "VAELoader", "inputs": {"vae_name": "sdxl_vae.safetensors"}}
    g["10"] = {"class_type": "LoraLoader", "inputs": {
        "lora_name": LORA, "strength_model": lora_w, "strength_clip": lora_w,
        "model": ["1", 0], "clip": ["1", 1]}}
    g["3"] = {"class_type": "CLIPSetLastLayer", "inputs": {"stop_at_clip_layer": -2, "clip": ["10", 1]}}
    g["4"] = {"class_type": "CLIPTextEncode",
              "inputs": {"text": f"{CHAR}, {SCENE}, {STYLE}", "clip": ["3", 0]}}
    g["5"] = {"class_type": "CLIPTextEncode", "inputs": {"text": NEG, "clip": ["3", 0]}}
    g["6"] = {"class_type": "EmptyLatentImage", "inputs": {"width": 832, "height": 1216, "batch_size": 1}}
    g["7"] = {"class_type": "KSampler", "inputs": {
        "seed": seed, "steps": 30, "cfg": 4.5, "sampler_name": "dpmpp_2m",
        "scheduler": "karras", "denoise": 1.0, "model": ["10", 0],
        "positive": ["4", 0], "negative": ["5", 0], "latent_image": ["6", 0]}}
    if hires:
        g["11"] = {"class_type": "LatentUpscaleBy",
                   "inputs": {"upscale_method": "nearest-exact", "scale_by": 1.4, "samples": ["7", 0]}}
        g["12"] = {"class_type": "KSampler", "inputs": {
            "seed": seed, "steps": 14, "cfg": 4.5, "sampler_name": "dpmpp_2m",
            "scheduler": "karras", "denoise": 0.42, "model": ["10", 0],
            "positive": ["4", 0], "negative": ["5", 0], "latent_image": ["11", 0]}}
        src = ["12", 0]
    else:
        src = ["7", 0]
    g["8"] = {"class_type": "VAEDecode", "inputs": {"samples": src, "vae": ["2", 0]}}
    g["9"] = {"class_type": "SaveImage", "inputs": {"filename_prefix": "q_" + tag, "images": ["8", 0]}}
    return g

jobs = []
avail = get("/object_info/LoraLoader")["LoraLoader"]["input"]["required"]["lora_name"][0]
out["lora_listed"] = [a for a in avail if "soyo" in a]
if out["lora_listed"]:
    for tag, ck in [("kohaku_s08", "kohaku-xl-epsilon-rev2.safetensors")]:
        try:
            r = post("/prompt", {"prompt": build(tag, ck)})
            jobs.append({"tag": tag, "pid": r.get("prompt_id")})
        except Exception as e:
            jobs.append({"tag": tag, "err": str(e)[:200]})
out["jobs"] = jobs
print(json.dumps(out, ensure_ascii=False, indent=1))
