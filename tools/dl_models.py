import json, os, subprocess

M = "/workload/ComfyUI/models"
os.makedirs(M + "/checkpoints", exist_ok=True)
os.makedirs(M + "/loras", exist_ok=True)
os.makedirs(M + "/vae", exist_ok=True)

JOBS = [
    ("https://huggingface.co/goofyai/Prefect_illustrious/resolve/main/prefect_illustrious_xl_v1.fp16.safetensors",
     M + "/checkpoints/prefect-illustrious-v1.safetensors", 6_900_000_000),
    ("https://huggingface.co/IbarakiDouji/WAI-NSFW-illustrious-SDXL/resolve/main/waiIllustriousSDXL_v170.safetensors",
     M + "/checkpoints/wai-illustrious-v17.safetensors", 6_900_000_000),
    ("https://huggingface.co/duongve/Loras_Diffusion_model/resolve/main/Illustrious_XL/illu_Nagasaki_Soyo-64.safetensors",
     M + "/loras/soyo_illu_duongve.safetensors", 100_000_000),
]

started = []
for url, dest, exp in JOBS:
    if os.path.exists(dest) and os.path.getsize(dest) >= exp * 0.98:
        started.append([os.path.basename(dest), "skip(exists)"])
        continue
    lf = open(dest + ".log", "w")
    p = subprocess.Popen(
        ["curl", "-sL", "-C", "-", "--retry", "5", "--retry-delay", "3", "-o", dest, url],
        stdout=lf, stderr=subprocess.STDOUT, start_new_session=True)
    started.append([os.path.basename(dest), "pid " + str(p.pid)])

print(json.dumps({"started": started}, ensure_ascii=False, indent=1))
