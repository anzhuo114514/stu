import json, os, subprocess, time

ROOT = "/workspace/ComfyUI/models"
LOG = "/workspace/inference/dl"
os.makedirs(LOG, exist_ok=True)
PROG = "/workspace/inference/dl_progress.json"

HF = "https://huggingface.co/"
JOBS = [
    # (repo, path_in_repo, dest_folder, expected_bytes)
    ("Comfy-Org/Qwen-Image-Edit_ComfyUI", "split_files/diffusion_models/qwen_image_edit_2511_bf16.safetensors", "diffusion_models", 40_860_000_000),
    ("Comfy-Org/Qwen-Image-Edit_ComfyUI", "split_files/text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors", "text_encoders", 9_380_000_000),
    ("Comfy-Org/Qwen-Image-Edit_ComfyUI", "split_files/vae/qwen_image_vae.safetensors", "vae", 250_000_000),
    ("Comfy-Org/z_image_turbo", "split_files/diffusion_models/z_image_turbo_bf16.safetensors", "diffusion_models", 12_310_000_000),
    ("Comfy-Org/z_image_turbo", "split_files/text_encoders/qwen_3_4b_fp8_mixed.safetensors", "text_encoders", 5_630_000_000),
    ("Comfy-Org/z_image_turbo", "split_files/vae/ae.safetensors", "vae", 340_000_000),
    ("Comfy-Org/Wan_2.2_ComfyUI_Repackaged", "split_files/diffusion_models/wan2.2_ti2v_5B_fp16.safetensors", "diffusion_models", 10_000_000_000),
    ("Comfy-Org/Wan_2.2_ComfyUI_Repackaged", "split_files/text_encoders/umt5_xxl_fp16.safetensors", "text_encoders", 11_370_000_000),
    ("Comfy-Org/Wan_2.2_ComfyUI_Repackaged", "split_files/vae/wan2.2_vae.safetensors", "vae", 1_410_000_000),
]

running = []
for repo, path, folder, exp in JOBS:
    dest_dir = os.path.join(ROOT, folder)
    os.makedirs(dest_dir, exist_ok=True)
    name = os.path.basename(path)
    dest = os.path.join(dest_dir, name)
    if os.path.exists(dest) and os.path.getsize(dest) >= exp * 0.98:
        continue
    url = HF + repo + "/resolve/main/" + path
    lf = open(os.path.join(LOG, name + ".log"), "w")
    p = subprocess.Popen(
        ["curl", "-sL", "-C", "-", "--retry", "5", "--retry-delay", "3",
         "--speed-limit", "200000", "--speed-time", "120", "-o", dest, url],
        stdout=lf, stderr=subprocess.STDOUT, start_new_session=True)
    running.append([name, dest, exp, p.pid])

# 进度：写一次快照后由 watch 脚本轮询读取（用 pid 判断存活）
def snap():
    rows = []
    for name, dest, exp, pid in running:
        cur = os.path.getsize(dest) if os.path.exists(dest) else 0
        alive = os.path.exists("/proc/%d" % pid)
        rows.append({"name": name, "gb": round(cur / 1e9, 2), "of": round(exp / 1e9, 2),
                     "pct": round(100.0 * cur / exp, 1), "alive": alive})
    return rows

json.dump({"t": time.time(), "jobs": snap()}, open(PROG, "w"), indent=1)
print(json.dumps({"started": len(running), "jobs": snap()}, ensure_ascii=False, indent=1))
