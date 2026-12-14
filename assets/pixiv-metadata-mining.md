# pixiv PNG 元数据挖掘（2026-12-14）

需求：找带 PNG 元信息的作品——拿到作者真实参数，而不是猜。
方法：搜索「長崎そよ」「MyGO AI」等标签，筛出原始图是 .png 的，按 PNG 文本块解析。

## 命中率

```
抓取      48 张（AI 标签优先）
PNG 原图   47 张
带元数据   33 张   ← 69%
格式分布   ComfyUI 15 / NovelAI V5 15 / A1111 3
```

脚本：`tools/px_meta_hunt.py`（抓+解析）、`tools/px_mine.py`（汇总统计）。
原始数据：`.tmp/px_png/_report.json`（全量元数据）、`_rows.json`（结构化）。

## 三条真配方

### 1. NovelAI V5 画师混合（13 张，同一个作者）

固定模板，靠 `::权重::` 混画师：

```
vivid color, 2::official style::, 0.5::blue archive style::, {{{no halo}}},
0.5::wuthering waves style::, 0.25::genshin impact style::, 0.35::honkai: star rail style::,
0.15::artist:marushin (denwa0214)::, 0.25::artist:danimaru::, 0.2::hwansang::,
0.3::artist:mojo (mojoawa)::, 0.35::artist:momoko (momopoco)::, 0.36::artist:pixie willow::
...
Source: NovelAI Diffusion V5 0ADF9AB7
```

要点：**先用「官方风格 + 作品风格」定基调，再叠多个画师做质感和笔触**。权重都在 0.2-0.5，没有单个画师超过 0.5。

**本地验证**（noobai + soyo_illu_top 0.85，cfg 5 / 28 步 / euler_ancestral）：
- `(artist:momoko (momopoco):1.0), (artist:danimaru:0.7)` → 柔和厚涂，最接近商业插画
- `(artist:danimaru:1.0), (artist:deyui:0.6)` → 硬边赛璐璐，色偏蓝
- `(artist:marushin (denwa0214):1.0), (artist:momoko:0.5)` → 高光重、眼型锐，色偏蓝

结论：画师 tag 在 Illustrious 系上可用，但**会带色偏**，负面必须加 `blue tint / cyan cast`。
成图：`成图/20261214_画师混合三档.jpg`

### 2. Illustrious 平涂线稿（A1111，WAI-Mature-illustrious-3）

```
<lora:add-detail-xl:1> <lora:Vivid Neon Colors:1> <lora:sdxl2-flat2-512b:1>
Steps: 25, Sampler: Euler a, CFG 5, 1280x720
Hires: 1.5x, R-ESRGAN 4x+ Anime6B, denoise 0.7
```

`sdxl2-flat2-512b` 就是那类「平涂」LoRA，配 add-detail 补细节，denoise 0.7 做高清放大。
这条正好补我们 flat_color 系列的选型。

### 3. Anima 生产级工作流（ComfyUI，带自定义节点）

作品 153082018，尺寸 2512×3344：

```
ckpt    anima\oneObsessionAnima_v40.safetensors      ← 社区 finetune
clip    qwen306b.safetensors   type=cosmos           ← 注意不是 stable_diffusion
vae     qwenImageVAE.safetensors
lora    anima\anima_detailTweaker.safetensors        ← 细节增强专用
节点    AnimaBoosterCheckpointLoader (BSS)           ← 加速/显存放
        AnimaTeaCache (BSS)  threshold 0.15, adaptive
正面    masterpiece, best quality, score_9, score_8, score_7, absurdres, newest,
        very aesthetic, amazing quality, highres, sensitive,
        @cowani, @Bang Dream! It's Mygo anime style-Remake, @ushikani, ...
```

三个新信息：
1. **CLIP type 用 `cosmos`**，不是我们一直用的 `stable_diffusion`
2. **@风格标签**：`@Bang Dream! It's Mygo anime style-Remake` 这种 @ 前缀是 Anima 生态里的风格预设名（LoRA 触发词或 style 库条目）
3. 有专门的 `anima_detailTweaker` 细节 LoRA 和 BSS 加速节点包

另外抓到一份 Jinja 模板提示词（WAI 工作流），用 `{% set %}` + wildcard 抽服装/背景/表情，属于批量生产用的写法。

## 立刻能用的三条

1. 本地试画师混合：momoko+danimaru 那组已经能出「柔和厚涂商业插画」味道
2. `sdxl2-flat2-512b` 值得下载，替换 fat_color_illu（它带绿偏色）
3. Anima 侧把 CLIP type 从 `stable_diffusion` 换 `cosmos` 试一次，看是不是社区默认

## 待办

- 下载 `oneObsessionAnima_v40` / `anima_detailTweaker` / BSS 节点，复刻那条 Anima 生产线
- 找 `@Bang Dream! It's Mygo anime style-Remake` 对应的 LoRA 或 style 条目
- 抓更多标签（mygo、バンドリ、AIイラスト）扩样本，把画师混合做成可复用模板
