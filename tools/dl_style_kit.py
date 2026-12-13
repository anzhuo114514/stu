import json, os, subprocess, time

def sh(c, t=60):
    p = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=t)
    return (p.stdout + p.stderr).strip()[:800]

M = "/workload/ComfyUI/models"
for d in ("checkpoints", "loras", "upscale_models", "vae"):
    os.makedirs(os.path.join(M, d), exist_ok=True)

TARGETS = [
    ("https://huggingface.co/goofyai/Prefect_illustrious/resolve/main/prefect_illustrious_xl_v1.fp16.safetensors",
     f"{M}/checkpoints/prefect-illustrious-v1.safetensors", 6_900_000_000, "prefect"),
    ("https://huggingface.co/duongve/Loras_Diffusion_model/resolve/main/Illustrious_XL/illu_Nagasaki_Soyo-64.safetensors",
     f"{M}/loras/soyo_illu_duongve.safetensors", 100_000_000, "duongve"),
    ("https://huggingface.co/Kim2091/AnimeSharp/resolve/main/4x-AnimeSharp.pth",
     f"{M}/upscale_models/4x-AnimeSharp.pth", 60_000_000, "animesharp"),
]

started = []
for url, dest, minb, tag in TARGETS:
    if os.path.isfile(dest) and os.path.getsize(dest) >= minb:
        continue
    sh(f"nohup curl -sL -C - --retry 6 --retry-delay 2 -o '{dest}' '{url}' > /workload/dl_{tag}.log 2>&1 &")
    started.append(tag)

# 等全部到位（最多 12 分钟）
deadline = time.time() + 720
while time.time() < deadline:
    ok = all(
        (not os.path.isfile(d)) or os.path.getsize(d) >= m
        for _, d, m, _ in TARGETS
    )
    if ok:
        break
    time.sleep(5)

out = {"started": started}
out["sizes"] = sh(f"ls -lh {M}/checkpoints {M}/loras {M}/upscale_models 2>&1 | grep -E 'safetensors|pth'")
print(json.dumps(out, ensure_ascii=False, indent=1))
