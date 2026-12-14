# 出图配方 v4 —— 双机流水线：Anima 定角色，noobai 定画风

写于 2026-12-14。**这是 v3 的升级版：把「角色稳定」和「画风质感」拆成两道工序。**

## 结论

单模型两头都想要，做不到：
- Anima 出角色最稳（标准 tag + 角色 LoRA），但画风是柔和动画质感，线稿弱
- noobai + 自训风格 LoRA 能出细线平涂，但角色一致性靠 LoRA 硬扛，换装容易飘

拆开跑：**Anima 出构图和角色 → SDXL img2img 上风格**，两道各用所长。

## 工序 A：Anima 底图（角色 + 构图 + 光）

```
底模  anima-aesthetic-v1.1.safetensors
编码  qwen_3_06b_base.safetensors（CLIPLoader type=stable_diffusion）
VAE   qwen_image_vae.safetensors
LoRA  nagasaki_soyo_anima 0.7
采样  er_sde / simple / cfg 4.5 / 28-30 步 / 832×1216 或 896×1216
```

提示词（animadex 标准 tag，角色段不动，只改服装与景别）：

```
masterpiece, best quality, score_7, safe.
nagasaki soyo, bang dream!, 1girl, solo,
blue eyes, brown hair, long hair, sidelocks, parted bangs, gentle expression,
<服装段>, <景别段>, <场景段>,
painterly anime illustration, soft airbrush shading, delicate lineart, cinematic lighting
```

景别段实测有效（不加就全是大头照）：

```
(full body:1.25), standing, walking in a corridor, feet visible
(cowboy shot:1.2), sitting sideways on a windowsill
(from above:1.15), lying on bed reading
(wide shot:1.2), standing at a grand piano, tall windows, volumetric light
```

## 工序 B：SDXL 风格化（细线 + 平涂 + 腮红）

```
底模  noobai-xl-v1.1.safetensors + sdxl_vae
LoRA  soyo_illu_top 0.85 → lilaxstyle_v2 1.0
CLIP  stop_at_clip_layer -2
采样  euler_ancestral / karras / cfg 4.8 / 26 步 / denoise 0.45-0.55
```

denoise 实测：
- **0.45** 保住原构图，线稿刚起，最安全
- **0.55** 风格明显（细线、腮红排线、平涂），仍不跑形 —— 推荐
- 0.65 以上开始过曝发白，衣服走形，不要用

正面：`lilaxstyle, nagasaki soyo, bang dream!, 1girl, solo, blue eyes, brown hair, long hair, sidelocks, parted bangs, clean lineart, flat coloring, blush, anime illustration`

负面必带：`(green tint:1.3), orange tint, sepia, purple hair, dark, color cast, plastic skin, blurry, 3d, cgi`

## 风格 LoRA v2（2026-12-14 训练）

```
数据    58 张原图（pixiv 65465378），832×1216，标注 "lilaxstyle, 1girl, solo, anime illustration"
网络    dim 64 / alpha 32 / unet only
优化    AdamW / lr 1e-4 / cosine / warmup 60 / bf16 / batch 4
步数    900（16 分 39 秒 on MI300X），每 300 存一次
产物    lilaxstyle_v2.safetensors（341MB），Release: mygo-pack-v1
```

v1（24 张 / dim32 / 600 步）已随旧 pod 丢失，v2 取代它，且风格更稳。

## 双机分工（两台 notebook 同时跑）

```
机器 A（Edge）   训练 / 重活：bootstrap + sd-scripts + sdxl_train_network
机器 B（Chrome） ComfyUI：8188（0.18.1，SDXL）+ 8189（0.48，Anima）
素材传递         机器 A 产出 → GitHub Release → 机器 B curl 拉（约 340MB/30s）
```

容器寿命约 1 小时，训练 + 出图必须错开排队：先发训练，再在另一台做底图。

## 坑（新增）

| 坑 | 现象 | 处理 |
|---|---|---|
| Anima 默认景别 | 六张全是大头照 | 显式写 full body / cowboy / wide shot |
| 融合 denoise 过高 | 0.65 全白过曝 | 卡在 0.5 ± 0.05 |
| 训练 batch 4 + dim64 | 4.3s/it，900 步要 64 分钟 | 等 latent cache 完会降到 1.1s/it，实际 16 分钟 |
| 拿 checkpoint 抢跑 | 只传 step600 就测 | 先传中间 ckpt 做早期验证，最终版另传 |
