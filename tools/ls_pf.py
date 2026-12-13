import json
import os
import subprocess

OUT = "/workload/inference/outputs"


def sh(c, t=30):
    p = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=t)
    return (p.stdout + p.stderr).strip()[:600]


files = []
if os.path.isdir(OUT):
    for f in sorted(os.listdir(OUT)):
        if f.startswith("pf_") or f.startswith("q_"):
            files.append({"n": f, "mb": round(os.path.getsize(os.path.join(OUT, f)) / 1048576, 1)})

print(json.dumps({
    "files": files,
    "queue": sh("curl -s -m 5 http://127.0.0.1:8189/queue | head -c 200"),
    "lora_mb": round(os.path.getsize("/workload/ComfyUI/models/loras/soyo_illu_top.safetensors") / 1048576, 1),
}, ensure_ascii=False, indent=1))
