import json, urllib.request

with urllib.request.urlopen("http://127.0.0.1:8188/object_info", timeout=60) as r:
    oi = json.loads(r.read().decode())

out = {}
keys = list(oi.keys())
out["total_nodes"] = len(keys)

# CLIPLoader 的 type 枚举
for n in ["CLIPLoader", "UNETLoader", "VAELoader", "CheckpointLoaderSimple", "DualCLIPLoader"]:
    if n in oi:
        req = oi[n].get("input", {}).get("required", {})
        out[n] = {k: (v[0] if not isinstance(v[0], list) else v[0]) for k, v in req.items()}

# 相关节点名
pats = ["qwen", "zimage", "z_image", "wan", "flux", "seedvr", "upscale", "textoverlay", "text_overlay"]
hits = {}
for p in pats:
    hits[p] = [k for k in keys if p.lower() in k.lower()]
out["hits"] = hits

# 逐个打印关键节点的输入（用于搭 workflow）
detail = {}
for n in hits.get("qwen", []) + hits.get("zimage", []) + hits.get("z_image", []) + hits.get("wan", []):
    d = oi.get(n, {})
    req = d.get("input", {}).get("required", {})
    detail[n] = {k: (v[0] if isinstance(v[0], list) else str(v[0])) for k, v in req.items()}
out["detail"] = detail

print(json.dumps(out, ensure_ascii=False)[:14000])
