# 社区资源调研（2026-12-13）

翻 civitai / HuggingFace / SeaArt / NGA 之后整理。核心结论：**自训 LoRA 的路子走错了**，
社区里已经有训练得更好的现成品，且参数选择有明确道理。

---

## 一、为什么自训的不如社区的

社区版 `Soyo-10.safetensors`（civitai id=110267，下载 2199，素世 LoRA 里最高）
的 safetensors 元数据全在：

| 项 | 社区版 | 本地自训 v1 | 差异影响 |
|---|---|---|---|
| 训练图数 | **104** | 19 | 5.5 倍 |
| network dim / alpha | **8 / 4** | 64 / 32 | **关键** |
| unet lr / te lr | 3e-4 / 6e-5 | 1e-4 / 5e-5 | 社区更激进但容量小 |
| 训练步数 | 290 | 1600 | — |
| 文件大小 | 48.6 MB | 436 MB | 1/9 |
| base | sdxl_base_v1-0 | — | 兼容 Illustrious |

**dim 8 vs 64 是根本差别。** dim 64 给了模型 8 倍容量去记训练图的细节，
包括那套近似校服的米色开衫；dim 8 只够学身份特征，服装细节留不住。
这正好解释了今天测出来的「LoRA 把灰西装推成米色开衫」——
不是提示词问题、不是强度问题，是**LoRA 学过头了**。

社区版元数据里的高频 tag：`syngsk(52)` 是作者签名 tag，其余是
`jewelry / looking at viewer / smile / dress / earrings` 等通用描述——
说明它把服装交给提示词，自己只锁脸。

## 二、素世 LoRA 全生态（civitai 公开 API 查的）

| id | 底模 | 文件 | 大小 | 下载 |
|---|---|---|---|---|
| **110267** | **Illustrious** | Soyo-10.safetensors | 48.6MB | **2199** ← 已下载 |
| 1552957 | Illustrious | Nagasaki SoyoV1-Nuclear1811-IL | 193MB | 1783 |
| 851115 | Illustrious | nagasaki_soyo_IlluXL | 40.9MB | 1134 |
| 2178044 | Illustrious | illu_Nagasaki_Soyo-64（duongve） | 109MB | 461 |
| 1436839 | Illustrious | nagasaki_soyo_v1（全服装） | 218MB | 407 |
| 2950607 | **Anima** | anima-v1（SeaArt 那个） | 87.6MB | 349 |
| 3052878 | **Anima** | Our Notes 版 | 87.6MB | 245 |
| 3018021 | Krea 2 | krea2_lora_v2.0 | 224MB | 145 |
| 3029925 | MOSS Image | MOSS_lora_c1-st8000 | 148MB | 98 |
| 3079015 | Anima | Lawson 联动服 | 43.9MB | 92 |

**下载限制**：Illustrious 系可直接下；**Anima / Krea2 / MOSS 全部返回 HTML 登录页**，
需要 civitai 账号 cookie。HF 上的 CivArchive 镜像（`LarryAIDraw/*`、`CyberHarem/*`）
都是 **SD 1.5** 版本，架构不兼容，白下。

## 三、模型世代（NGA 社区讨论的共识）

> "noob 是在 ill 上训练的，所以 noob 对提示词响应程度理论上比 ill 更优；
> 不过这俩归在 SDXL 生态已经比较老了，最近正被 anima 系、krea2 系、moss 系取代。
> **如果仍然不想离开 SDXL 系，最强的是 chenkin noob**。"

排序（社区口径）：

```
SDXL 系（将淘汰）：chenkin noob > noob > Illustrious > WAI
新世代：          anima 系（DiT, Qwen 文本编码器）> krea2 > moss
```

Anima 被评价为「已经比 Illustrious 和 Krea 2 更好，Qwen 编码器完胜 CLIP」，
且**不到 6 GB 显存就能跑、能训 LoRA**，对 MI300X 是降维打击。

## 四、Anima 全套件（HF，免费，无需登录）

`circlestone-labs/Anima`：

| 文件 | 大小 | 用途 |
|---|---|---|
| `diffusion_models/anima-aesthetic-v1.1.safetensors` | 3.9G | 推荐主用 |
| `diffusion_models/anima-base-v1.0.safetensors` | 3.89G | 底版 |
| `diffusion_models/anima-turbo-v1.2.safetensors` | 3.9G | 快速版 |
| `text_encoders/qwen_3_06b_base.safetensors` | 1.11G | **必须** |
| `vae/qwen_image_vae.safetensors` | 0.24G | **必须** |

共 5.25G，比 SDXL 的 6.5G 还小。ComfyUI 原生支持（split-file loader：
`UNETLoader` + `CLIPLoader` + `VAELoader`），不是单文件 checkpoint。

Anima 的提示词要写成 `自然语言描述` + `Description:` 分隔符风格，
支持 Danbooru tag 与自然语言混写。**原生认识素世**（知识截止 2025-09），
理论上可以零 LoRA 出角色。

## 五、下一步该怎么做

1. **马上能做**：用已下载的 `soyo_illu_top`（dim 8）替换自训 LoRA，
   配 `prefect-illustrious` 底模 + 文档里的 painterly 配方重跑。这是当前最优组合。
2. **值得投入**：搭 Anima 环境（5.25G，10 分钟），验证「零 LoRA 出素世」。
   如果成立，整个自训 LoRA 的投入都可以放弃。
3. **不必再走**：继续用 dim 64 重训。要么降到 dim 8-16 + 40-60 张精选图，
   要么直接放弃自训改用社区版。

## 六、踩坑记录

- civitai 的 `/api/download/models/<vid>` **不带 `?fileId=` 时**某些模型返回 HTML 登录页，
  带上也一样——差别在模型本身是否要求登录（新模型普遍要求）。
- HF 上的 `CyberHarem/*`、`LarryAIDraw/*` 素世仓库看着很美（几十个步数检查点、
  14 种服装预览图），**全是 SD 1.5**，SDXL 底模加载会报维度不匹配。
  下载前先用 `tools/inspect_lora.py` 读头部判架构，别浪费时间。
- safetensors 判断架构的窍门：读头 8 字节拿 JSON 长度，看张量 shape 里
  有没有 2048（SDXL）/ 768（SD1.5）。
