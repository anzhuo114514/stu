import json, os, subprocess, time

def sh(c, t=60):
    try:
        p = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=t)
        return (p.stdout + p.stderr).strip()
    except Exception as e:
        return "ERR " + str(e)[:300]

CK = "/workload/ComfyUI/models/checkpoints"
LO = "/workload/ComfyUI/models/loras"
os.makedirs(CK, exist_ok=True)
os.makedirs(LO, exist_ok=True)

TOK = os.environ.get("GH_TOK", "")
if not TOK:
    print(json.dumps({"warn": "GH_TOK 未设置，跳过 LoRA Release 下载"}, ensure_ascii=False))

out = {}

KURL = "https://huggingface.co/KBlueLeaf/Kohaku-XL-Epsilon-rev2/resolve/main/kohaku-xl-epsilon-rev2.safetensors"
KDEST = CK + "/kohaku-xl-epsilon-rev2.safetensors"
if os.path.isfile(KDEST) and os.path.getsize(KDEST) > 6_000_000_000:
    out["kohaku"] = "present %d" % os.path.getsize(KDEST)
else:
    sh(f"nohup curl -sL -C - --retry 5 --retry-delay 3 -o {KDEST} '{KURL}' > /workload/dl_kohaku.log 2>&1 &")
    out["kohaku"] = "started"

for step in ["1600", "1200"]:
    name = f"soyo_kohaku_v1-step0000{step}.safetensors"
    dest = f"{LO}/{name}"
    if os.path.isfile(dest) and os.path.getsize(dest) > 400_000_000:
        out[f"lora_{step}"] = "present"
        continue
    url = f"https://github.com/anzhuo114514/stu/releases/download/soyo-lora-v1/{name}"
    sh(f"nohup curl -sL -H 'Authorization: Bearer {TOK}' --retry 4 -o {dest} '{url}' > /workload/dl_lora{step}.log 2>&1 &")
    out[f"lora_{step}"] = "started"

time.sleep(12)
out["ckpt"] = sh(f"ls -lh {CK} | grep -E 'kohaku|noobai|prefect'")
out["loras"] = sh(f"ls -lh {LO} | grep -vE '^total|put_loras'")
out["klog"] = sh("tail -2 /workload/dl_kohaku.log 2>&1")
out["l16"] = sh("tail -2 /workload/dl_lora1600.log 2>&1")
out["jobs"] = sh("pgrep -af 'curl -sL' | head -6")
print(json.dumps(out, ensure_ascii=False, indent=1))
