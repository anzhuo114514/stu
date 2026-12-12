#!/usr/bin/env bash
# AMD AI Notebooks · 出图环境一键重建
#
# 新容器里跑这一条：
#   cd /workload && git clone https://github.com/anzhuo114514/stu.git stu && bash stu/bootstrap.sh
#
# 全程约 10-12 分钟（模型 21G，HF 直连约 55MB/s）
# 重建后：ComfyUI 0.48 在 8189，出图在 /workload/inference/outputs

set -u
R=/workload/ComfyUI
M=$R/models
OUT=/workload/inference/outputs

echo "==== 1/4  ComfyUI 上游 ===="
if [ ! -f "$R/main.py" ]; then
  cd /workload
  git clone --depth 1 https://github.com/comfyanonymous/ComfyUI.git ComfyUI 2>/dev/null || {
    echo "git 不通，改走 tarball"
    curl -sL -o /workload/c.tgz https://codeload.github.com/comfyanonymous/ComfyUI/tar.gz/refs/heads/master
    rm -rf "$R" && mkdir -p "$R"
    tar xzf /workload/c.tgz -C "$R" --strip-components=1
    rm -f /workload/c.tgz
  }
fi
grep -m1 __version__ "$R/comfyui_version.py" 2>/dev/null || echo "version unknown"

echo "==== 2/4  依赖（排掉 torch 系，保 ROCm 版）===="
if [ -f "$R/requirements.txt" ]; then
  python - "$R/requirements.txt" <<'PY'
import sys
src, dst = sys.argv[1], "/tmp/req_keep.txt"
keep = []
for line in open(src):
    s = line.strip()
    low = s.lower()
    if not s or low.startswith(("torch", "torchvision", "torchaudio", "--extra-index-url", "-f ", "--find-links")):
        continue
    keep.append(s)
open(dst, "w").write("\n".join(keep) + "\n")
print("requirements kept: %d" % len(keep))
PY
  python -m pip install -q -r /tmp/req_keep.txt 2>&1 | tail -5
fi
python -c "import torch;print('torch', torch.__version__, 'cuda', torch.cuda.is_available())"

echo "==== 3/4  模型（并行下载，已存在则跳过）===="
mkdir -p "$M/checkpoints" "$M/loras" "$M/vae" "$M/upscale_models" "$OUT"

dl() {  # dl <url> <dest> <minBytes>
  local url="$1" dest="$2" min="${3:-1000000}"
  if [ -f "$dest" ] && [ "$(stat -c%s "$dest" 2>/dev/null || echo 0)" -ge "$min" ]; then
    echo "  skip $(basename "$dest")"
    return 0
  fi
  echo "  get  $(basename "$dest")"
  curl -sL -C - --retry 4 --retry-delay 3 -o "$dest" "$url" &
}

dl "https://huggingface.co/goofyai/Prefect_illustrious/resolve/main/prefect_illustrious_xl_v1.fp16.safetensors" \
   "$M/checkpoints/prefect-illustrious-v1.safetensors" 6900000000
dl "https://huggingface.co/Laxhar/noobai-XL-1.1/resolve/main/NoobAI-XL-v1.1.safetensors" \
   "$M/checkpoints/noobai-xl-v1.1.safetensors" 7000000000
dl "https://huggingface.co/duongve/Loras_Diffusion_model/resolve/main/Illustrious_XL/illu_Nagasaki_Soyo-64.safetensors" \
   "$M/loras/soyo_illu_duongve.safetensors" 100000000
dl "https://huggingface.co/stabilityai/sdxl-vae/resolve/main/sdxl_vae.safetensors" \
   "$M/vae/sdxl_vae.safetensors" 300000000
dl "https://huggingface.co/Kim2091/AnimeSharp/resolve/main/4x-AnimeSharp.pth" \
   "$M/upscale_models/4x-AnimeSharp.pth" 60000000
dl "https://huggingface.co/lokCX/4x-Ultrasharp/resolve/main/4x-UltraSharp.pth" \
   "$M/upscale_models/4x-UltraSharp.pth" 60000000
wait
echo "  done"

echo "==== 4/4  起服务 ===="
pkill -f "main.py --listen" 2>/dev/null
sleep 1
cd "$R"
nohup python main.py --listen --port 8189 --output-directory "$OUT" > /workload/comfyui.log 2>&1 &
for i in $(seq 1 60); do
  sleep 2
  if curl -s -m 3 http://127.0.0.1:8189/system_stats >/dev/null 2>&1; then
    echo "  ComfyUI up on 8189"
    break
  fi
done
curl -s http://127.0.0.1:8189/system_stats | head -c 300
echo
echo "==== 模型清单 ===="
ls -lh "$M/checkpoints" "$M/loras" "$M/vae" "$M/upscale_models" 2>/dev/null | grep -E 'safetensors|pth' | awk '{print "  "$5"\t"$9}'
echo "==== 完成 ===="
