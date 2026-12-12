import json, os, subprocess, glob, sys

ROOT = "/workspace/ComfyUI"
out = {}

# 1) comfy 存活
try:
    import urllib.request
    with urllib.request.urlopen("http://127.0.0.1:8188/system_stats", timeout=5) as r:
        st = json.loads(r.read().decode())
    out["comfy_alive"] = True
    out["comfy"] = {
        "version": st.get("system", {}).get("comfyui_version"),
        "py": st.get("system", {}).get("python_version"),
        "torch": st.get("system", {}).get("pytorch_version"),
        "devices": [
            {"name": d.get("name"), "vram_total_gb": round(d.get("vram_total", 0) / 1e9, 1),
             "vram_free_gb": round(d.get("vram_free", 0) / 1e9, 1)}
            for d in st.get("devices", [])
        ],
    }
except Exception as e:
    out["comfy_alive"] = False
    out["comfy_err"] = str(e)[:200]

# 2) 磁盘
try:
    s = os.statvfs("/workspace")
    out["disk"] = {"free_gb": round(s.f_bavail * s.f_frsize / 1e9, 1),
                   "total_gb": round(s.f_blocks * s.f_frsize / 1e9, 1)}
except Exception as e:
    out["disk"] = str(e)

# 3) models 目录逐项
mroot = os.path.join(ROOT, "models")
mm = {}
if os.path.isdir(mroot):
    for d in sorted(os.listdir(mroot)):
        p = os.path.join(mroot, d)
        if not os.path.isdir(p):
            continue
        files = []
        for f in sorted(os.listdir(p)):
            fp = os.path.join(p, f)
            if os.path.isfile(fp):
                files.append(f + "  " + str(round(os.path.getsize(fp) / 1e6, 1)) + "MB")
        if files:
            mm[d] = files
out["models"] = mm

# 4) custom_nodes
cn = os.path.join(ROOT, "custom_nodes")
nodes = []
if os.path.isdir(cn):
    for d in sorted(os.listdir(cn)):
        nodes.append(d + ("/" if os.path.isdir(os.path.join(cn, d)) else ""))
out["custom_nodes"] = nodes

# 5) 关键 python 包
pk = {}
for mod in ["diffusers", "transformers", "accelerate", "safetensors", "insightface",
            "onnxruntime", "xformers", "sageattention", "flash_attn", "peft",
            "imageio_ffmpeg", "av", "torchvision", "numpy", "opencv-python", "cv2",
            "controlnet_aux", "segment_anything", "ultralytics"]:
    try:
        m = __import__(mod)
        pk[mod] = getattr(m, "__version__", "?")
    except Exception:
        pass
out["pkgs"] = pk

# 6) 是否有 ffmpeg / git / aria2
bins = {}
for b in ["ffmpeg", "git", "aria2c", "python3"]:
    try:
        r = subprocess.run(["which", b], capture_output=True, text=True, timeout=5)
        bins[b] = r.stdout.strip() or None
    except Exception:
        bins[b] = None
out["bins"] = bins

# 7) 工作区其他大目录
out["workspace"] = []
for d in sorted(os.listdir("/workspace")):
    p = os.path.join("/workspace", d)
    if os.path.isdir(p):
        try:
            out["workspace"].append(d + "/")
        except Exception:
            pass

# 8) 已生成图数量
for od in ["/workspace/inference/outputs", "/workspace/ComfyUI/output"]:
    if os.path.isdir(od):
        fs = glob.glob(os.path.join(od, "**", "*.png"), recursive=True)
        out.setdefault("outputs", {})[od] = len(fs)

print(json.dumps(out, ensure_ascii=False, indent=1))
