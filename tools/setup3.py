import json, os, subprocess, time, urllib.request

ROOT = "/workspace/ComfyUI"
OUT = "/workspace/inference/outputs"
LOG = "/workspace/inference/comfyui.log"
os.makedirs(OUT, exist_ok=True)
os.makedirs("/workspace/inference", exist_ok=True)
out = {}

def sh(c, t=600):
    try:
        r = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=t)
        return ((r.stdout or "") + (r.stderr or "")).strip()[-1600:]
    except Exception as e:
        return "EXC " + str(e)[:200]

out["py"] = sh("which python; python -V; python -c \"import torch;print('torch',torch.__version__,'cuda',torch.cuda.is_available(),torch.cuda.get_device_name(0))\" 2>&1 | head -3")

# ---- 1) 取 ComfyUI ----
if not os.path.exists(os.path.join(ROOT, "main.py")):
    out["git"] = sh("cd /workspace && timeout 150 git clone --depth 1 https://github.com/comfyanonymous/ComfyUI.git 2>&1 | tail -4", 200)
    if not os.path.exists(os.path.join(ROOT, "main.py")):
        out["tarball"] = sh(
            "cd /workspace && curl -sL --retry 3 -o comfy.tgz https://codeload.github.com/comfyanonymous/ComfyUI/tar.gz/refs/heads/master"
            " && rm -rf ComfyUI && mkdir -p ComfyUI && tar xzf comfy.tgz -C ComfyUI --strip-components=1 && rm -f comfy.tgz && ls -l ComfyUI/main.py", 300)
else:
    out["git"] = "exists"

out["version"] = sh("grep -m1 '__version__' %s/comfyui_version.py 2>/dev/null; git -C %s log -1 --format='%%h %%ad' --date=short 2>/dev/null" % (ROOT, ROOT))

# ---- 2) 依赖（必须排掉 torch 系，否则会覆盖 ROCm 版） ----
req = os.path.join(ROOT, "requirements.txt")
if os.path.exists(req):
    keep, dropped = [], []
    for line in open(req):
        s = line.strip()
        low = s.lower()
        if not s:
            continue
        if low.startswith(("torch", "torchvision", "torchaudio", "--extra-index-url", "-f ", "--find-links")):
            dropped.append(s)
            continue
        keep.append(s)
    open("/tmp/req_keep.txt", "w").write("\n".join(keep) + "\n")
    out["req"] = {"kept": len(keep), "dropped": dropped[:6]}
    out["pip"] = sh("python -m pip install -q -r /tmp/req_keep.txt 2>&1 | tail -6", 900)

out["torch_after"] = sh("python -c \"import torch;print(torch.__version__, torch.cuda.is_available())\" 2>&1 | head -2")
out["comfy_pkgs"] = sh("python -c \"import comfy;print('comfy ok')\" 2>&1 | tail -2")

# ---- 3) 起 ComfyUI ----
def up():
    try:
        with urllib.request.urlopen("http://127.0.0.1:8188/system_stats", timeout=4) as r:
            return json.loads(r.read().decode())
    except Exception:
        return None

if not up():
    lf = open(LOG, "a")
    subprocess.Popen(
        ["python", "main.py", "--listen", "--port", "8188", "--output-directory", OUT],
        cwd=ROOT, stdout=lf, stderr=subprocess.STDOUT, start_new_session=True)

st = None
for _ in range(150):
    st = up()
    if st:
        break
    time.sleep(2)

out["comfy_ready"] = bool(st)
if st:
    out["devices"] = [d.get("name") for d in st.get("devices", [])]
    out["comfy_ver"] = (st.get("system") or {}).get("comfyui_version")
    out["torch"] = (st.get("system") or {}).get("pytorch_version")
    out["vram_gb"] = round(((st.get("devices") or [{}])[0].get("vram_total", 0)) / 1e9, 1)

try:
    tail = open(LOG, errors="ignore").read().strip().splitlines()[-12:]
    out["log_tail"] = "\n".join(tail)
except Exception as e:
    out["log_tail"] = "ERR " + str(e)

print(json.dumps(out, ensure_ascii=False, indent=1))
