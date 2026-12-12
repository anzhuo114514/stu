#!/usr/bin/env bash
# 素世角色 LoRA 训练（SDXL / kohya sd-scripts）
# 用法：bash /workload/train/train_soyo.sh [max_steps]
set -u

SD=/workload/sd-scripts
BASE=/workload/ComfyUI/models/checkpoints/kohaku-xl-epsilon-rev2.safetensors
DATA=/workload/train/img
OUTD=/workload/train/model
LOGD=/workload/train/logs
NAME=${NAME:-soyo_kohaku_v1}
STEPS=${1:-1600}

mkdir -p "$OUTD" "$LOGD"

cd "$SD" || exit 1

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
  --unet_lr=1e-4 \
  --lr_scheduler=cosine \
  --lr_warmup_steps=80 \
  --train_batch_size=2 \
  --max_train_steps="$STEPS" \
  --save_every_n_steps=400 \
  --optimizer_type=AdamW8bit \
  --mixed_precision=bf16 \
  --save_precision=bf16 \
  --cache_latents \
  --cache_latents_to_disk \
  --gradient_checkpointing \
  --caption_extension=.txt \
  --shuffle_caption \
  --keep_tokens=2 \
  --max_data_loader_n_workers=4 \
  --persistent_data_loader_workers \
  --seed=42 \
  2>&1 | tee -a "$LOGD/train.log"

echo "=== done: $OUTD/$NAME.safetensors ==="
ls -lh "$OUTD"/*.safetensors 2>/dev/null | tail -5
