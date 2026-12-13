import json, os, subprocess, time

def sh(c, t=60):
    try:
        p = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=t)
        return (p.stdout + p.stderr).strip()[:1200]
    except Exception as e:
        return "ERR " + str(e)[:250]

CK = "/workload/ComfyUI/models/checkpoints/kohaku-xl-epsilon-rev2.safetensors"
OUT = "/workload/inference/outputs"
os.makedirs(OUT, exist_ok=True)

out = {}
# 等 kohaku 下完（≥6.9G）或超时
target = 6_900_000_000
for _ in range(60):
    s = os.path.getsize(CK) if os.path.isfile(CK) else 0
    if s >= target:
        break
    time.sleep(5)
out["kohaku_bytes"] = os.path.getsize(CK) if os.path.isfile(CK) else 0

# 起 ComfyUI（8189）
running = sh("curl -s -m 2 http://127.0.0.1:8189/system_stats | head -c 60")
if "comfyui_version" not in running:
    sh("pkill -f 'main.py --listen' 2>/dev/null; sleep 1")
    sh(f"cd /workload/ComfyUI && nohup python3 main.py --listen --port 8189 --output-directory {OUT} > /workload/comfyui.log 2>&1 &")
    for _ in range(50):
        time.sleep(3)
        if "comfyui_version" in sh("curl -s -m 2 http://127.0.0.1:8189/system_stats"):
            break
out["api"] = sh("curl -s -m 5 http://127.0.0.1:8189/system_stats | head -c 200")
out["log_tail"] = sh("tail -12 /workload/comfyui.log")
print(json.dumps(out, ensure_ascii=False, indent=1))
