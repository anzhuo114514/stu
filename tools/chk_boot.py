import json, os, subprocess

def sh(c, t=30):
    try:
        p = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=t)
        return (p.stdout + p.stderr).strip()
    except Exception as e:
        return "ERR " + str(e)[:300]

out = {}
out["boot_tail"] = sh("tail -25 /workload/boot.log 2>&1")
out["boot_running"] = sh("pgrep -af 'bootstrap.sh|curl -sL' | head -8")
out["sizes"] = sh("ls -lh /workload/ComfyUI/models/checkpoints /workload/ComfyUI/models/loras /workload/ComfyUI/models/vae /workload/ComfyUI/models/upscale_models 2>&1 | grep -E 'safetensors|pth|total'")
out["comfy_8189"] = sh("curl -s -m 3 http://127.0.0.1:8189/system_stats | head -c 200 || echo NOAPI")
out["comfy_8188"] = sh("curl -s -m 3 http://127.0.0.1:8188/system_stats | head -c 200 || echo NOAPI")
print(json.dumps(out, ensure_ascii=False, indent=1))
