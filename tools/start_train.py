import json
import os
import subprocess
import time

SH = r"""#!/usr/bin/env bash
set -u
SD=/workload/sd-scripts
BASE=/workload/ComfyUI/models/checkpoints/kohaku-xl-epsilon-rev2.safetensors
DATA=/workload/train/img
OUTD=/workload/train/model
LOGD=/workload/train/logs
NAME=soyo_kohaku_v1
STEPS=1600

mkdir -p "$OUTD" "$LOGD"
cd "$SD"

accelerate launch --num_cpu_threads_per_process 8 --mixed_precision bf16 \
  sdxl_train_network.py \
  --pretrained_model_name_or_path="$BASE" \
  --train_data_dir="$DATA" \
  --output_dir="$OUTD" \
  --output_name="$NAME" \
  --logging_dir="$LOGD" \
  --resolution=1024 \
  --enable_bucket --min_bucket_reso=768 --max_bucket_reso=1344 \
  --network_module=networks.lora \
  --network_dim=64 \
  --network_alpha=32 \
  --learning_rate=1e-4 \
  --text_encoder_lr=5e-5 \
  --lr_scheduler=cosine \
  --lr_warmup_steps=80 \
  --train_batch_size=2 \
  --max_train_steps="$STEPS" \
  --save_every_n_steps=400 \
  --save_model_as=safetensors \
  --optimizer_type=AdamW \
  --mixed_precision=bf16 \
  --save_precision=bf16 \
  --cache_latents \
  --caption_extension=.txt \
  --shuffle_caption \
  --keep_tokens=2 \
  --max_data_loader_n_workers=4 \
  --persistent_data_loader_workers \
  --seed=42 \
  2>&1 | tee -a "$LOGD/train.log"
"""

os.makedirs("/workload/train", exist_ok=True)
open("/workload/train/train_soyo.sh", "w").write(SH)

out = {}
# 训练前清掉可能占用显存的 ComfyUI
out["prekill"] = subprocess.run(
    "pkill -f 'main.py --listen' 2>/dev/null; sleep 2; echo done",
    shell=True, capture_output=True, text=True).stdout.strip()[:80]

lf = open("/workload/train/train.log", "w")
p = subprocess.Popen(["bash", "/workload/train/train_soyo.sh"],
                     stdout=lf, stderr=subprocess.STDOUT, start_new_session=True)
time.sleep(5)
out["pid"] = p.pid
out["alive"] = p.poll() is None
out["log_head"] = open("/workload/train/train.log", errors="ignore").read()[-1500:]
print(json.dumps(out, ensure_ascii=False, indent=1))
