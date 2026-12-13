import json, os, subprocess

def sh(c, t=30):
    try:
        p = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=t)
        return (p.stdout + p.stderr).strip()[:1500]
    except Exception as e:
        return "ERR " + str(e)[:200]

out = {}
out["ckpt"] = sh("ls -lh /workload/ComfyUI/models/checkpoints 2>&1 | grep safetensors")
out["loras"] = sh("ls -lh /workload/ComfyUI/models/loras 2>&1 | grep safetensors")
out["vae"] = sh("ls -lh /workload/ComfyUI/models/vae 2>&1 | grep safetensors")
out["outs"] = sh("ls -t /workload/inference/outputs 2>&1 | head -10")
out["api"] = sh("curl -s -m 5 http://127.0.0.1:8189/object_info/LoraLoader | head -c 400")
out["log"] = sh("tail -5 /workload/comfyui.log 2>&1")
print(json.dumps(out, ensure_ascii=False, indent=1))
