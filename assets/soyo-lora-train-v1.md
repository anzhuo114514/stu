# 素世 LoRA 训练记录（v1）

## 2026-12-13 · 容器 jupyter-user-261212172343-c079c75b

### 结果
- 产出：`soyo_kohaku_v1-step{0400,0800,1200,1600}.safetensors`，各 0.456 GB
- 保存于机器 `/workload/train/model/`，已上传 GitHub Release `soyo-lora-v1`
- 终值 loss ≈ 0.108（avr），步速 1.02s/it，总耗时约 28 分钟

### 训练配置
| 项 | 值 |
|---|---|
| 脚本 | kohya sd-scripts `sdxl_train_network.py` |
| 底模 | kohaku-xl-epsilon-rev2.safetensors |
| 数据 | 19 张 pixiv 高人气单人素世图（SFW 为主，含 3 张 R-18 风格参照），1024 长边 + caption txt |
| caption 触发词 | `nagasaki soyo`（keep_tokens=2 锁前两段） |
| network | LoRA dim 64 / alpha 32，lr 1e-4（TE 5e-5），cosine + warmup 80 |
| 优化器 | **AdamW**（AdamW8bit/bitsandbytes 在 ROCm 上崩容器，勿用） |
| 精度 | bf16，batch 2，bucket 768-1344 |
| 步数 | 1600，每 400 步存档 |
| seed | 42 |

### 踩坑实录（重要）
1. **AdamW8bit + ROCm 容器崩**：首次 502 疑云实际是两层叠加——先是缺 `ftfy`（ModuleNotFoundError，退而求其次全补了 sd-scripts 依赖），**真正的雷不是 ROCm 本身**。
2. `start_train.py` 内嵌脚本要和 `train_soyo.sh` 同步改，否则跑的是旧参数（本次事故根源）。
3. 传素材用 kernel 分块直传（`upload_via_kernel.js`），38 文件 6 分 39 秒；**Git Bash 下必须 `MSYS_NO_PATHCONV=1`**，否则 `/workload` 被转成 `C:\...\PortableGit\workload`。
4. contents API 逐文件 PUT 会把 Jupyter 打崩（502）；HttpOnly session cookie 拿不到，**本机 curl 无法直接下载**，大文件走 GitHub Release 中转（单文件上限 2G）。

### 待办
- [ ] 用 1600 版在 ComfyUI（8189）+ kohaku 底模下出图验证相似度
- [ ] 对比 step1200 / step1600 两版
- [ ] 如脸仍不准 → 提高素材量（再扒 20-30 张）或 dim 128
- [ ] 同法可复制到爱音/灯/波奇（素材同名替换即可）
