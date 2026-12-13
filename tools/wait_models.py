import json, os, subprocess, time

def sh(c, t=60):
    try:
        p = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=t)
        return (p.stdout + p.stderr).strip()[:1200]
    except Exception as e:
        return "ERR " + str(e)[:200]

CK = "/workload/ComfyUI/models/checkpoints/kohaku-xl-epsilon-rev2.safetensors"
LO = "/workload/ComfyUI/models/loras"
os.makedirs(LO, exist_ok=True)
TOK = os.environ.get("GH_TOK", "")

out = {}
LNAME = "soyo_kohaku_v1-step00001600.safetensors"
LDEST = os.path.join(LO, LNAME)
if not (os.path.isfile(LDEST) and os.path.getsize(LDEST) > 400_000_000):
    url = "https://github.com/anzhuo114514/stu/releases/download/soyo-lora-v1/" + LNAME
    sh(f"nohup curl -sL -H 'Authorization: Bearer {TOK}' --retry 5 -o {LDEST} '{url}' > /workload/dl_l2.log 2>&1 &")
    out["lora"] = "started"

# 等 kohaku 与 LoRA 都到位
targets = [(CK, 6_900_000_000), (LDEST, 400_000_000)]
for _ in range(120):
    ok = all((os.path.isfile(p) and os.path.getsize(p) >= s) for p, s in targets)
    if ok:
        break
    time.sleep(5)

out["ckpt_size"] = os.path.getsize(CK) if os.path.isfile(CK) else 0
out["lora_size"] = os.path.getsize(LDEST) if os.path.isfile(LDEST) else 0
out["ckpt"] = sh(f"ls -lh {CK} 2>&1")
out["loras"] = sh(f"ls -lh {LO} 2>&1 | grep safetensors")
out["lora_log"] = sh("tail -3 /workload/dl_l2.log 2>&1")
print(json.dumps(out, ensure_ascii=False, indent=1))
