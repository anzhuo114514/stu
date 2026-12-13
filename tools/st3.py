import base64
import json
import os
import subprocess

LP = "/workload/ComfyUI/models/loras/soyo_illu_top.safetensors"
CK = "/workload/ComfyUI/models/checkpoints/prefect-illustrious-v1.safetensors"
OUT = "/workload/inference/outputs"

outs = []
if os.path.isdir(OUT):
    outs = sorted(f for f in os.listdir(OUT) if f.startswith("q_"))

print(json.dumps({
    "lora_mb": round(os.path.getsize(LP) / 1048576, 1) if os.path.isfile(LP) else 0,
    "prefect_gb": round(os.path.getsize(CK) / 1073741824, 2) if os.path.isfile(CK) else 0,
    "outs": outs,
}, ensure_ascii=False))
