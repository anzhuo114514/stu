"""读 safetensors 头部，从张量形状判断基础架构（SD1.5 / SDXL / DiT）"""
import json
import struct
import os
import glob

d = r"C:\Users\minec\Desktop\lan-project\models"

for p in sorted(glob.glob(os.path.join(d, "*.safetensors"))):
    name = os.path.basename(p)
    size_mb = os.path.getsize(p) / 1024 / 1024
    try:
        with open(p, "rb") as f:
            n = struct.unpack("<Q", f.read(8))[0]
            if n <= 0 or n > 200_000_000:
                print(f"{name:34s} {size_mb:7.1f}MB  [不是 safetensors]")
                continue
            head = json.loads(f.read(n).decode("utf-8"))
    except Exception as e:
        print(f"{name:34s} {size_mb:7.1f}MB  [读取失败 {e}]")
        continue

    tensors = {k: v for k, v in head.items() if k != "__metadata__"}
    dims = set()
    for v in tensors.values():
        sh = v.get("shape") or []
        if len(sh) == 2:
            dims.add(tuple(sh))
        elif len(sh) == 4:
            dims.add(tuple(sh))

    # 判定：SD1.5 的 cross-attn 是 768；SDXL 有 2048 和 1280；DiT 形状不同
    flat = [d0 for sh in dims for d0 in sh]
    if 2048 in flat:
        arch = "SDXL / Illustrious / Pony"
    elif 768 in flat:
        arch = "SD 1.5"
    elif any(x in flat for x in (2560, 1920, 1536)):
        arch = "DiT 系（Anima/Flux 类似）"
    else:
        arch = "未知"

    meta = head.get("__metadata__") or {}
    keys = list(tensors.keys())[:2]
    print(f"{name:34s} {size_mb:7.1f}MB  {len(tensors):5d} tensors  {arch}")
    if keys:
        print(f"    样例键: {keys[0]}")
    if meta:
        print(f"    meta: {json.dumps(meta, ensure_ascii=False)[:180]}")
