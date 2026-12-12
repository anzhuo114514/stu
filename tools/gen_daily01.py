import json, os, subprocess, time, urllib.request, urllib.error, random

R = "/workload/ComfyUI"
OUT = "/workload/inference/outputs"
LOG = "/workload/comfyui.log"
os.makedirs(OUT, exist_ok=True)
API = "http://127.0.0.1:8188"
out = {}

def get(p, t=10):
    with urllib.request.urlopen(API + p, timeout=t) as r:
        return json.loads(r.read().decode())

def post(p, obj, t=30):
    data = json.dumps(obj).encode()
    req = urllib.request.Request(API + p, data=data, headers={"content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=t) as r:
        return json.loads(r.read().decode())

# 1) 确保服务在跑，且能看到新模型
alive = False
try:
    get("/system_stats", 4); alive = True
except Exception:
    pass
if not alive:
    lf = open(LOG, "a")
    subprocess.Popen(["python", "main.py", "--listen", "--port", "8188", "--output-directory", OUT],
                     cwd=R, stdout=lf, stderr=subprocess.STDOUT, start_new_session=True)
    for _ in range(60):
        try:
            get("/system_stats", 3); alive = True; break
        except Exception:
            time.sleep(2)

ckpts = get("/object_info/CheckpointLoaderSimple")["CheckpointLoaderSimple"]["input"]["required"]["ckpt_name"][0]
loras = get("/object_info/LoraLoader")["LoraLoader"]["input"]["required"]["lora_name"][0]
out["ckpts"] = ckpts
out["loras"] = loras

if "prefect-illustrious-v1.safetensors" not in ckpts:
    out["need_restart"] = "checkpoint not scanned, restarting"
    subprocess.run("pkill -f 'main.py --listen' ; sleep 3", shell=True)
    lf = open(LOG, "a")
    subprocess.Popen(["python", "main.py", "--listen", "--port", "8188", "--output-directory", OUT],
                     cwd=R, stdout=lf, stderr=subprocess.STDOUT, start_new_session=True)
    for _ in range(90):
        try:
            get("/system_stats", 3)
            ckpts = get("/object_info/CheckpointLoaderSimple")["CheckpointLoaderSimple"]["input"]["required"]["ckpt_name"][0]
            loras = get("/object_info/LoraLoader")["LoraLoader"]["input"]["required"]["lora_name"][0]
            break
        except Exception:
            time.sleep(2)
    out["ckpts2"] = ckpts
    out["loras2"] = loras

POS = """She sits on sunlit stone steps under a ginkgo canopy, chin propped on both hands, looking up at the camera with a soft closed-mouth smile, one ankle tucked behind her heel.
solo, 1girl, nagasaki soyo, brown hair, long wavy hair, blue eyes, half-closed eyes, gentle smile, looking at viewer,
beret, white shirt, puff short sleeves, ruffle collar, beige skirt, white socks, loafers,
sitting, knees together, hands on own face, head tilt,
stone stairs, fallen yellow leaves, ginkgo tree, autumn foliage, (blurred background:1.25), bokeh,
(soft shade on subject:1.2), gentle fill light on face, (rim light on hair:1.1), dappled light on skirt,
detailed skin, subsurface scattering, glossy lips, soft blush, wet eye highlight, (natural skin tone:1.15),
painterly brushwork, thick paint on skin and cloth, soft airbrush gradient, delicate lineart,
shallow depth of field, film grain, cinematic color grading, balanced exposure"""

NEG = """(worst quality, low quality:1.4), lowres, bad anatomy, bad hands, extra digits, fewer digits, missing fingers,
watermark, signature, text, jpeg artifacts, blurry, oversaturated, plastic skin, 3d render, cgi, doll,
airbrushed too smooth, extra limbs, fused fingers, (deformed face:1.2), asymmetric eyes, cross-eyed,
overexposed, blown out highlights, washed out, yellow cast, monochrome tint, hazy glow, flat lighting,
lens flare haze"""

seed = random.randint(1, 2**31 - 1)
W, H = 832, 1216

wf = {
  "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "prefect-illustrious-v1.safetensors"}},
  "2": {"class_type": "CLIPSetLastLayer", "inputs": {"clip": ["1", 1], "stop_at_clip_layer": -2}},
  "3": {"class_type": "LoraLoader", "inputs": {"model": ["1", 0], "clip": ["2", 0],
        "lora_name": "soyo_illu_duongve.safetensors", "strength_model": 0.8, "strength_clip": 0.8}},
  "4": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": POS}},
  "5": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": NEG}},
  "6": {"class_type": "EmptyLatentImage", "inputs": {"width": W, "height": H, "batch_size": 1}},
  "7": {"class_type": "KSampler", "inputs": {"model": ["3", 0], "positive": ["4", 0], "negative": ["5", 0],
        "latent_image": ["6", 0], "seed": seed, "steps": 30, "cfg": 5.0,
        "sampler_name": "euler_ancestral", "scheduler": "normal", "denoise": 1.0}},
  "8": {"class_type": "LatentUpscaleBy", "inputs": {"samples": ["7", 0], "upscale_method": "nearest-exact", "scale_by": 1.4}},
  "9": {"class_type": "KSampler", "inputs": {"model": ["3", 0], "positive": ["4", 0], "negative": ["5", 0],
        "latent_image": ["8", 0], "seed": seed + 1, "steps": 12, "cfg": 5.0,
        "sampler_name": "euler_ancestral", "scheduler": "normal", "denoise": 0.4}},
  "10": {"class_type": "VAEDecode", "inputs": {"samples": ["9", 0], "vae": ["1", 2]}},
  "11": {"class_type": "SaveImage", "inputs": {"images": ["10", 0], "filename_prefix": "soyo_daily_02"}},
}

t0 = time.time()
res = post("/prompt", {"prompt": wf})
pid = res.get("prompt_id")
out["prompt_id"] = pid
out["seed"] = seed

files = []
for _ in range(120):
    time.sleep(2)
    try:
        h = get("/history/" + pid, 10)
    except Exception:
        continue
    if pid in h:
        st = h[pid]
        outs = (st.get("outputs") or {}).get("11", {}).get("images", [])
        files = [os.path.join(OUT, o.get("subfolder", ""), o["filename"]) for o in outs]
        out["status"] = (st.get("status") or {}).get("status_str")
        break

out["secs"] = round(time.time() - t0, 1)
out["files"] = files
out["sizes"] = {os.path.basename(f): round(os.path.getsize(f) / 1e6, 2) for f in files if os.path.exists(f)}
if not files:
    out["queue"] = get("/queue", 8)
print(json.dumps(out, ensure_ascii=False, indent=1))
