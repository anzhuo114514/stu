import json, os, subprocess, time, urllib.request, glob

R = "/workload/ComfyUI"
OUT = "/workload/inference/outputs"
LOG = "/workload/comfyui.log"
out = {}
def sh(c, t=60):
    try:
        r = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=t)
        return ((r.stdout or "") + (r.stderr or "")).strip()[:1000]
    except Exception as e:
        return "EXC " + str(e)[:100]

out["ls"] = sh("ls -la %s | head -14" % R)
out["ver"] = sh("grep -m1 __version__ %s/comfyui_version.py 2>/dev/null; git -C %s log -1 --format='%%h %%ad' --date=short 2>/dev/null" % (R, R))

# 模型全量清单
mm = {}
mroot = os.path.join(R, "models")
if os.path.isdir(mroot):
    for d in sorted(os.listdir(mroot)):
        p = os.path.join(mroot, d)
        if not os.path.isdir(p):
            continue
        fs = []
        for f in sorted(os.listdir(p)):
            fp = os.path.join(p, f)
            if os.path.isfile(fp) and os.path.getsize(fp) > 1e6:
                fs.append(f + " " + str(round(os.path.getsize(fp) / 1e6, 1)) + "MB")
        if fs:
            mm[d] = fs
out["models"] = mm
out["custom_nodes"] = sh("ls %s/custom_nodes 2>/dev/null | head -10" % R)

# 起服务
def up():
    try:
        with urllib.request.urlopen("http://127.0.0.1:8188/system_stats", timeout=4) as r:
            return json.loads(r.read().decode())
    except Exception:
        return None

if not up():
    os.makedirs(OUT, exist_ok=True)
    lf = open(LOG, "a")
    subprocess.Popen(["python", "main.py", "--listen", "--port", "8188", "--output-directory", OUT],
                     cwd=R, stdout=lf, stderr=subprocess.STDOUT, start_new_session=True)
    for _ in range(60):
        if up():
            break
        time.sleep(2)

st = up()
out["comfy"] = bool(st)
if st:
    out["devices"] = [d.get("name") for d in st.get("devices", [])]
    out["ver_live"] = (st.get("system") or {}).get("comfyui_version")
    out["torch"] = (st.get("system") or {}).get("pytorch_version")
    out["vram_gb"] = round(((st.get("devices") or [{}])[0].get("vram_total", 0)) / 1e9, 1)
out["log"] = sh("tail -8 %s 2>/dev/null" % LOG)

print(json.dumps(out, ensure_ascii=False, indent=1))
