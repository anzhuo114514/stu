import json, urllib.request

API = "http://127.0.0.1:8189"

# ---- 角色段（style-notes.md 3.1 固定段）----
CHAR = ("solo, 1girl, nagasaki soyo, (blue eyes:1.25), long wavy brown hair, parted bangs, "
        "soft round face, gentle closed-mouth smile, half-closed eyes, slender")

# ---- 风格段：日常向（painterly，接近参考图 1/4）----
STYLE_PAINTERLY = ("painterly rendering, soft airbrush gradient, delicate lineart, "
                   "smooth detailed skin, subsurface scattering, glossy lips, soft blush, "
                   "(natural skin tone:1.15), (overcast soft light:1.2), neutral white balance, "
                   "shallow depth of field, (out of focus background:1.2), film grain, "
                   "balanced exposure, subtle rim light, gentle fill light")

# ---- 风格段：Lilax 细线风 ----
STYLE_LILAX = ("clean lineart, cel shading, (hard shadow:1.15), single light source, "
               "(colored shadow:1.15), neutral lighting, even lighting, "
               "(correct exposure:1.2), (rich blacks:1.05), skin tone preserved, "
               "high contrast, detailed eyes, anime coloring, crisp edges, two-tone shading")

# ---- 场景段 ----
SCENE = ("indoors, cafe, quiet cafe, afternoon, by window, window seat, (medium shot:1.1), "
         "eye-level, three-quarter view, seated, wooden table, latte, coffee cup, "
         "blurred scenery, shallow depth of field, daily life, "
         "white blouse, cardigan, pleated skirt")

NEG = ("monochrome, grayscale, monochromatic, color cast, single-color image, overexposed, "
       "blown highlights, thick paint, impasto, plastic skin, waxy skin, glossy skin, "
       "harsh specular highlights, (worst quality, low quality:1.4), bad anatomy, "
       "bad hands, extra digits, watermark, signature, text, jpeg artifacts, 3d, cgi, "
       "(-1.5::flat_color::), (-1::artist collaboration::)")

LORA = "soyo_illu_duongve.safetensors"


def post(p, obj, t=300):
    req = urllib.request.Request(API + p, data=json.dumps(obj).encode(),
                                 headers={"content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=t) as r:
        return json.loads(r.read().decode())


def get(p, t=90):
    with urllib.request.urlopen(API + p, timeout=t) as r:
        return json.loads(r.read().decode())


def build(tag, ckpt, style, lora_w, hires, sampler, cfg, steps, seed=930001):
    g = {}
    g["1"] = {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": ckpt}}
    g["2"] = {"class_type": "VAELoader", "inputs": {"vae_name": "sdxl_vae.safetensors"}}
    g["10"] = {"class_type": "LoraLoader", "inputs": {
        "lora_name": LORA, "strength_model": lora_w, "strength_clip": lora_w,
        "model": ["1", 0], "clip": ["1", 1]}}
    g["3"] = {"class_type": "CLIPSetLastLayer", "inputs": {"stop_at_clip_layer": -2, "clip": ["10", 1]}}
    pos = f"{CHAR}, {SCENE}, {style}"
    g["4"] = {"class_type": "CLIPTextEncode", "inputs": {"text": pos, "clip": ["3", 0]}}
    g["5"] = {"class_type": "CLIPTextEncode", "inputs": {"text": NEG, "clip": ["3", 0]}}
    g["6"] = {"class_type": "EmptyLatentImage", "inputs": {"width": 832, "height": 1216, "batch_size": 1}}
    g["7"] = {"class_type": "KSampler", "inputs": {
        "seed": seed, "steps": steps, "cfg": cfg, "sampler_name": sampler,
        "scheduler": "karras", "denoise": 1.0, "model": ["10", 0],
        "positive": ["4", 0], "negative": ["5", 0], "latent_image": ["6", 0]}}

    if hires:
        g["11"] = {"class_type": "LatentUpscaleBy",
                   "inputs": {"upscale_method": "nearest-exact", "scale_by": 1.4, "samples": ["7", 0]}}
        g["12"] = {"class_type": "KSampler", "inputs": {
            "seed": seed, "steps": 14, "cfg": cfg, "sampler_name": sampler,
            "scheduler": "karras", "denoise": 0.42, "model": ["10", 0],
            "positive": ["4", 0], "negative": ["5", 0], "latent_image": ["11", 0]}}
        dec_src = ["12", 0]
    else:
        dec_src = ["7", 0]

    g["8"] = {"class_type": "VAEDecode", "inputs": {"samples": dec_src, "vae": ["2", 0]}}

    if hires:
        g["20"] = {"class_type": "UpscaleModelLoader", "inputs": {"model_name": "4x-AnimeSharp.pth"}}
        g["21"] = {"class_type": "ImageUpscaleWithModel", "inputs": {"upscale_model": ["20", 0], "image": ["8", 0]}}
        g["22"] = {"class_type": "ImageScaleBy",
                   "inputs": {"upscale_method": "lanczos", "scale_by": 0.45, "image": ["21", 0]}}
        img_src = ["22", 0]
    else:
        img_src = ["8", 0]

    g["9"] = {"class_type": "SaveImage", "inputs": {"filename_prefix": "sty_" + tag, "images": img_src}}
    return g


# A=旧做法(对照)  B=日常向配方  C=Lilax  D=日常向无hires
PLAN = [
    ("A_old_kohaku_bare", "kohaku-xl-epsilon-rev2.safetensors",
     "fine lineart, flat coloring, soft gradient shading, detailed eyes",
     0.65, False, "euler_ancestral", 5.5, 28),
    ("B_prefect_painterly_hires", "prefect-illustrious-v1.safetensors",
     STYLE_PAINTERLY, 0.9, True, "dpmpp_2m", 4.5, 30),
    ("C_prefect_lilax_hires", "prefect-illustrious-v1.safetensors",
     STYLE_LILAX, 0.9, True, "dpmpp_2m", 4.5, 30),
    ("D_prefect_painterly_nohires", "prefect-illustrious-v1.safetensors",
     STYLE_PAINTERLY, 0.9, False, "dpmpp_2m", 4.5, 30),
]

ck = get("/object_info/CheckpointLoaderSimple")["CheckpointLoaderSimple"]["input"]["required"]["ckpt_name"][0]
lo = get("/object_info/LoraLoader")["LoraLoader"]["input"]["required"]["lora_name"][0]
rep = {"has_prefect": any("prefect" in a for a in ck),
       "has_duongve": any("duongve" in a for a in lo)}
if not (rep["has_prefect"] and rep["has_duongve"]):
    rep["ck"] = ck
    rep["lo"] = lo
    print(json.dumps(rep, ensure_ascii=False, indent=1))
else:
    jobs = []
    for tag, ckpt, style, lw, hires, smp, cfg, st in PLAN:
        try:
            r = post("/prompt", {"prompt": build(tag, ckpt, style, lw, hires, smp, cfg, st)})
            jobs.append({"tag": tag, "pid": r.get("prompt_id")})
        except Exception as e:
            jobs.append({"tag": tag, "err": str(e)[:250]})
    rep["jobs"] = jobs
    print(json.dumps(rep, ensure_ascii=False, indent=1))
