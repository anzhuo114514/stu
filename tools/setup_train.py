import json, os, subprocess, time

out = {}
def sh(c, t=600, cwd=None):
    try:
        r = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=t, cwd=cwd)
        return ((r.stdout or "") + (r.stderr or "")).strip()[-900:]
    except Exception as e:
        return "EXC " + str(e)[:150]

SD = "/workload/sd-scripts"
if not os.path.exists(SD + "/sdxl_train_network.py"):
    out["clone"] = sh("cd /workload && rm -rf sd-scripts && timeout 300 git clone --depth 1 https://github.com/kohya-ss/sd-scripts.git 2>&1 | tail -3", 340)
else:
    out["clone"] = "exists"

out["files"] = sh("ls %s | head -8" % SD)

# 依赖：只装训练必需的，排 torch
deps = ["accelerate", "transformers", "diffusers", "safetensors", "einops", "omegaconf",
        "opencv-python-headless", "pillow", "numpy", "bitsandbytes" ]
out["pip"] = sh("python -m pip install -q " + " ".join(deps) + " 2>&1 | tail -6", 900)
out["torch"] = sh("python -c \"import torch;print(torch.__version__, torch.cuda.is_available())\" 2>&1 | head -2")

# 训练数据目录
for d in ["/workload/train/img/10_soyo", "/workload/train/model", "/workload/train/logs"]:
    os.makedirs(d, exist_ok=True)
out["dirs"] = sh("ls -d /workload/train/*")

print(json.dumps(out, ensure_ascii=False, indent=1))
