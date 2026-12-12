import json, os, subprocess, time, urllib.request, shutil

LAT = "/workload/ComfyUI-latest"
OLD = "/workload/ComfyUI"
MODELS = OLD + "/models"
out = {}

def sh(c, t=600, cwd=None):
    try:
        r = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=t, cwd=cwd)
        return ((r.stdout or "") + (r.stderr or "")).strip()[-1400:]
    except Exception as e:
        return "EXC " + str(e)[:200]

# 1) 拉上游
if not os.path.exists(LAT + "/main.py"):
    out["clone"] = sh("cd /workload && rm -rf ComfyUI-latest && timeout 300 git clone --depth 1 https://github.com/comfyanonymous/ComfyUI.git ComfyUI-latest 2>&1 | tail -3", 340)
else:
    out["clone"] = "exists"
out["ver"] = sh("grep -m1 __version__ %s/comfyui_version.py 2>/dev/null; git -C %s log -1 --format='%%h %%ad %%s' --date=short" % (LAT, LAT))

# 2) 共用模型目录
if os.path.isdir(LAT):
    mp = os.path.join(LAT, "models")
    if os.path.islink(mp):
        pass
    else:
        if os.path.isdir(mp):
            shutil.rmtree(mp, ignore_errors=True)
        os.symlink(MODELS, mp)
    out["models_link"] = sh("ls -ld %s/models; ls %s/models | head -5" % (LAT, LAT))

# 3) 依赖（排掉 torch 系）
req = os.path.join(LAT, "requirements.txt")
if os.path.exists(req):
    keep = []
    for line in open(req):
        s = line.strip()
        low = s.lower()
        if not s or low.startswith(("torch", "torchvision", "torchaudio", "--extra-index-url", "-f ", "--find-links")):
            continue
        keep.append(s)
    open("/tmp/req_lat.txt", "w").write("\n".join(keep) + "\n")
    out["pip"] = sh("python -m pip install -q -r /tmp/req_lat.txt 2>&1 | tail -8", 900)

out["torch"] = sh("python -c \"import torch;print(torch.__version__)\" 2>&1 | head -2")

# 4) 起 8189
def up(port, t=4):
    try:
        with urllib.request.urlopen("http://127.0.0.1:%d/system_stats" % port, timeout=t) as r:
            return json.loads(r.read().decode())
    except Exception:
        return None

OUTD = "/workload/inference/outputs"
os.makedirs(OUTD, exist_ok=True)
if not up(8189):
    lf = open("/workload/comfyui_latest.log", "a")
    subprocess.Popen(["python", "main.py", "--listen", "--port", "8189", "--output-directory", OUTD],
                     cwd=LAT, stdout=lf, stderr=subprocess.STDOUT, start_new_session=True)

st = None
for _ in range(120):
    st = up(8189)
    if st:
        break
    time.sleep(2)

out["latest_up"] = bool(st)
if st:
    out["latest_ver"] = (st.get("system") or {}).get("comfyui_version")
    out["latest_devices"] = [d.get("name") for d in st.get("devices", [])]
out["log"] = sh("tail -10 /workload/comfyui_latest.log 2>/dev/null")

print(json.dumps(out, ensure_ascii=False, indent=1))
