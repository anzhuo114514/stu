# 出图配方 v3 —— 训练风格 LoRA 复刻作者画风

写于 2026-12-13 21:55。**本文替代 recipe-v2 作为主力配方。**

## 结论

画风不能靠提示词描述，只能靠权重学。从参考图作者（pixiv 65465378）抓 24 张原图，
在 noobai-xl-v1.1 上训 600 步 LoRA（6 分 50 秒，dim 32 / alpha 16 / lr 1e-4），
触发词 `lilaxstyle`，效果立刻接近原画。

## 已实测配方（当前最优）

```
底模   noobai-xl-v1.1.safetensors
VAE    sdxl_vae.safetensors（外挂，必须）
LoRA   soyo_illu_top           0.85
       lilaxstyle（自训风格）    1.0
       flat_color_illu（社区）   0.25
       micro_details_illu（社区）0.3
CLIP   stop_at_clip_layer = -2
采样   euler_ancestral / karras / cfg 4.8 / 30 步 → 1.3x → 12 步 denoise 0.35
尺寸   832×1216
```

正面骨架：

```
lilaxstyle, nagasaki soyo, 1girl, solo, close-up, portrait, upper body, looking at viewer,
smile, open mouth, upper teeth, blue eyes, (warm brown hair:1.2), wavy long hair, blush,
white background, simple background, anime illustration, masterpiece, best quality
```

负面骨架（关键是防偏色与防糊）：

```
(worst quality, low quality:1.4), lowres, bad anatomy, extra digits, watermark, text,
detailed background, scenery, dark, color cast, (green tint:1.3), orange tint, sepia,
purple hair, green hair, 3d, cgi, blurry, closed mouth, sleepy, frizzy hair
```

## 踩过的坑（按代价排序）

| 坑 | 现象 | 处理 |
|---|---|---|
| 平涂 LoRA 权重过高 | 头发发绿发灰 | flat_color_illu 压到 0.25 |
| warm sunset / autumn 词 | 整图琥珀色 | 全部删掉，负面上 (green/orange tint) |
| IP-Adapter 权重 0.5+ | 肤色整体炸红 | 上限 0.45，且必须配 neutral white balance |
| prefect + 平涂叠 | 发色变洋红 | 换 noobai 做底模 |
| 只靠提示词写画风 | 线稿消失、脸变糊 | 必须训风格 LoRA |
| kohaku + 平涂 | 发色褪成灰白 | 不适合这套叠法 |

## 风格 LoRA 训练参数

```
底模    noobai-xl-v1.1（与生成时一致）
数据    24 张原图，832×1216，统一标注 "lilaxstyle, 1girl, solo, anime illustration"
        num_repeats 25
网络    dim 32 / alpha 16 / unet only
优化    AdamW / lr 1e-4 / cosine / warmup 40 / bf16
步数    600（batch 4，约 7 分钟 on MI300X）
产物    lilaxstyle.safetensors（170MB，另有 200/400/600 三个中间 checkpoint）
```

## 已知不足

- 发丝仍偏碎，原画是整块发束 + 奶油色带状高光
- 眼睛比原画小一圈，原画虹膜有白色星点
- 脸型比原画略长

下一步：抓 48 张重训 v2（dim 64 / 900 步），或补眼部与发丝专项词。
