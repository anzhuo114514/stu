#!/usr/bin/env python3
"""
在容器里一次跑完：依赖 → 模型 → 起 ComfyUI → 验证就绪。
用法（容器内）:  python3 pod_setup.py
所有端口固定 8189，所有脚本里的 API 常量都指向它。
"""
import json
import os
import subprocess
import sys
import time

R = "/workload/ComfyUI"
M = R + "/models"
OUT = "/workload/inference/outputs"
CK = M + "/checkpoints"
LO = M + "/loras"
VA = M + "/vae"

KOH = "https://huggingface.co/KBlueLeaf/Kohaku-XL-Epsilon-rev2/resolve/main/kohaku-xl-epsilon-rev2.safetensors"
VAE = "https://huggingface.co/stabilityai/sdxl-vae/resolve/main/sdxl_vae.safetensors"
LOR = "https://github.com/anzhuo114514/stu/releases/download/soyo-lora-v1/soyo_kohaku_v1-step00001600.safetensors"


def sh(cmd, t=600):
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=t)
    return (p.stdout + p.stderr).strip()


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def step_dirs():
    for d in (CK, LO, VA, M + "/upscale_models", OUT):
        os.makedirs(d, exist_ok=True)
    log("目录就绪")


def step_deps():
    """ComfyUI 依赖，排掉 torch 系以保住镜像自带的 ROCm 版。"""
    req = R + "/requirements.txt"
    if not os.path.isfile(req):
        log("没有 requirements.txt，跳过")
        return
    keep = "/tmp/req_keep.txt"
    code = f'''
import sys
src, dst = "{req}", "{keep}"
keep = []
for line in open(src):
    s = line.strip(); low = s.lower()
    if not s or low.startswith(("torch", "torchvision", "torchaudio",
                                 "--extra-index-url", "-f ", "--find-links")):
        continue
    keep.append(s)
open(dst, "w").write("\\n".join(keep) + "\\n")
print("kept", len(keep))
'''
    open("/tmp/_req.py", "w").write(code)
    log(sh(f"python3 /tmp/_req.py"))
    log("pip install ...")
    out = sh(f"pip install -q -r {keep} 2>&1 | tail -3")
    log(out or "pip ok")
    log(sh("python3 -c 'import torch,torchvision;print(\"torch\",torch.__version__,torchvision.__version__)'"))


def step_models():
    """三个文件并行下载，已存在且大小够就跳过。"""
    tok = os.environ.get("GH_TOK", "")
    jobs = [
        (KOH, CK + "/kohaku-xl-epsilon-rev2.safetensors", 6_900_000_000, ""),
        (VAE, VA + "/sdxl_vae.safetensors", 300_000_000, ""),
        (LOR, LO + "/soyo_kohaku_v1-step00001600.safetensors", 400_000_000,
         f"-H 'Authorization: Bearer {tok}'" if tok else ""),
    ]
    started = []
    for url, dest, minb, hdr in jobs:
        name = os.path.basename(dest)
        if os.path.isfile(dest) and os.path.getsize(dest) >= minb:
            log(f"跳过 {name}（已存在）")
            continue
        if "github.com" in url and not hdr:
            log(f"跳过 {name}（GH_TOK 未设置）")
            continue
        logf = "/workload/dl_" + name[:12] + ".log"
        sh(f"nohup curl -sL -C - --retry 6 --retry-delay 2 {hdr} -o '{dest}' '{url}' > {logf} 2>&1 &")
        started.append(dest)
        log(f"开始下载 {name}")

    # 等全部到位
    deadline = time.time() + 900
    while time.time() < deadline:
        done = all(
            (not os.path.isfile(d)) or os.path.getsize(d) >= m
            for d, m in [(CK + "/kohaku-xl-epsilon-rev2.safetensors", 6_900_000_000),
                         (VA + "/sdxl_vae.safetensors", 300_000_000)]
        )
        if done:
            break
        time.sleep(5)
    log("模型检查:\n" + sh(f"ls -lh {CK} {VA} {LO} 2>&1 | grep safetensors"))


def step_start(port=8189):
    if "comfyui_version" in sh(f"curl -s -m 2 http://127.0.0.1:{port}/system_stats"):
        log(f"ComfyUI 已在 {port} 运行")
        return True
    sh(f"pkill -f 'main.py --listen' 2>/dev/null; sleep 1")
    sh(f"cd {R} && nohup python3 main.py --listen --port {port} "
       f"--output-directory {OUT} > /workload/comfyui.log 2>&1 &")
    for _ in range(60):
        time.sleep(3)
        if "comfyui_version" in sh(f"curl -s -m 2 http://127.0.0.1:{port}/system_stats"):
            log(f"ComfyUI 起来了（{port}）")
            return True
    log("启动失败，日志尾部:\n" + sh("tail -25 /workload/comfyui.log"))
    return False


def main():
    t0 = time.time()
    log("=== pod_setup 开始 ===")
    step_dirs()
    step_deps()
    step_models()
    ok = step_start()
    if ok:
        log("模型清单:")
        log(sh(f'curl -s http://127.0.0.1:8189/object_info/CheckpointLoaderSimple '
               f'| python3 -c "import json,sys;d=json.load(sys.stdin);'
               f'print([x for x in d[\\"CheckpointLoaderSimple\\"][\\"input\\"][\\"required\\"][\\"ckpt_name\\"][0] if x.endswith(\\".safetensors\\")])"'))
    log(f"=== 完成，用时 {time.time()-t0:.0f}s ===")


if __name__ == "__main__":
    main()
