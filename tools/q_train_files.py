import json, os, re, subprocess
out = {}
out["alive"] = subprocess.run("pgrep -f sdxl_train_network >/dev/null && echo yes || echo dead",
                              shell=True, capture_output=True, text=True).stdout.strip()
d = "/workload/train/model"
saf = []
if os.path.isdir(d):
    for f in sorted(os.listdir(d)):
        if f.endswith(".safetensors"):
            saf.append({"f": f, "gb": round(os.path.getsize(os.path.join(d, f))/1e9, 3)})
out["saved"] = saf
log = ""
try:
    log = open("/workload/train/train.log", errors="ignore").read()
except Exception:
    pass
steps = re.findall(r"(\d+)/1600 \[", log)
out["last_step"] = steps[-1] if steps else None
out["loss"] = re.findall(r"avr_loss=([\d.]+)", log)[-2:]
print(json.dumps(out, ensure_ascii=False, indent=1))
