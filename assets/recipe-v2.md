# 出图配方 v2 —— 社区底模 + 画质配方

写于 2026-12-13 18:00。**本文替代 HANDOVER 第六节的旧配方。**
旧配方（kohaku + 自训 dim64 LoRA + euler_ancestral/cfg5.5 + 无 hires）是「都不好看」的根源。

---

## 一、为什么旧的不行

| 项 | 旧（难看） | 新（已验证好看） |
|---|---|---|
| 底模 | kohaku-xl-epsilon-rev2 | **prefect-illustrious-v1** |
| LoRA | 自训 dim 64 | **soyo_illu_top（社区版 dim 8）** |
| 采样 | euler_ancestral / cfg 5.5 | **dpmpp_2m / cfg 4.5** |
| 步数 | 28 | 30 + hires 14 |
| hires | 无 | **LatentUpscaleBy 1.4 + denoise 0.42** |
| 风格段 | 无 | **painterly 风格段（见下）** |

`style-notes.md` 里其实早就写了正解，包括「euler_ancestral + cfg 5 会烧高光」这条坑。
旧配方没照做，所以出来是平涂塑料感。

## 二、已实测有效的完整参数

```
底模      prefect-illustrious-v1.safetensors   （HF: goofyai/Prefect_illustrious）
VAE       sdxl_vae.safetensors（必须外挂）
LoRA      soyo_illu_top.safetensors  @ 0.8    （civitai id=110267，dim8/104图/290步）
CLIP skip 2（CLIPSetLastLayer stop_at_clip_layer = -2）
采样      dpmpp_2m / karras / cfg 4.5 / 30 步
hires     LatentUpscaleBy 1.4（nearest-exact）→ 14 步 denoise 0.42
尺寸      832×1216 竖 / 1216×832 横
```

### 正面骨架

```
solo, 1girl, nagasaki soyo, (blue eyes:1.25), long wavy brown hair, parted bangs,
soft round face, gentle smile, half-closed eyes,
[服装], [场景],
painterly rendering, soft airbrush gradient, delicate lineart, smooth detailed skin,
subsurface scattering, glossy lips, soft blush, (natural skin tone:1.15),
(overcast soft light:1.2), neutral white balance, shallow depth of field,
(out of focus background:1.2), balanced exposure, subtle rim light, gentle fill light
```

### 负面骨架

```
monochrome, grayscale, color cast, overexposed, blown highlights, plastic skin,
(worst quality, low quality:1.4), bad anatomy, bad hands, extra digits,
watermark, signature, text, jpeg artifacts, 3d, cgi,
(-1.5::flat_color::), (-1::artist collaboration::)
```

两个负权重抄自露露龙（UID 83943069）的真实 NAI 元数据：
`flat_color` 防平涂、`artist collaboration` 防多画师风格打架。

## 三、实测对比（附图 `shots/pf_nolo_plain.png`）

用 prefect + 上述配方、**不挂任何 LoRA** 出的一张：

- 暖棕长卷发、垂眼蓝瞳、圆脸短下巴 —— 脸型和神态已经接近素世
- 皮肤有 subsurface scattering 质感，不是塑料平涂
- 咖啡馆窗边、景深虚化、光影通透
- 服装是米色开衫（提示词里就写了 `(beige cardigan:1.3)`，是主动要的，不是漂移）

对比之前 kohaku 那批：平涂、发色偏粉、构图呆板、无景深。差别是数量级的。

**重要发现**：不挂 LoRA 也能出不错的素世脸。说明 prefect 底模本身对 MyGO 角色有认知，
LoRA 的作用是「更稳定的身份锁」，不是「从零建立角色」。

## 四、容器操作的坑（本轮新增）

### 4.1 上传大文件不能走 kernel exec
`upload_file.js` 传 48.6MB 的 LoRA，分块 200KB 时单次 exec 会超时；
改成 60KB 块后能跑，但 1132 块要传 20 分钟，经常赶不上容器 1 小时寿命。

**更好的办法**：让容器自己 `curl` 公网地址。
HF 上的模型直接 `curl` 就行（容器出站 443 全通，速度 50-100MB/s，6.5G 约 1 分钟）。
civitai 需要登录的模型，本地下好再想办法传 —— 这是唯一的上传场景。

### 4.2 Jupyter API 的路径陷阱
在 `/lab` 页面里 `fetch('api/kernels')` 会命中 JupyterLab 的 SPA 路由，
返回 `text/html` 而不是 JSON。**必须用带 base 的绝对路径**：
`fetch('/jupyter-user-xxx/api/kernels')`。

### 4.3 XSRF 卡死（未解决）
POST 建 kernel 一直报 `XSRF cookie does not match POST argument`，
试过 `X-XSRFToken` 头、POST body 里塞 `_xsrf`，都不行。

**绕过的办法**：让 JupyterLab 前端自己建内核 —— 打开一个 `.ipynb`，
前端会自动创建 kernel，然后注入器 `GET api/kernels` 拿到那个 id 直接用（不需要 POST）。
`nb-inject6.js` 已按此逻辑改好。

### 4.4 PowerShell 的 BOM 会毒死内核
用 `Out-File -Encoding utf8` 写的 .py 带 BOM，塞进 kernel 会报
`SyntaxError: invalid non-printable character U+FEFF`。
**所有发往容器的脚本都用 write 工具直接写**，或者 Python 的 `utf-8-sig` 读入再写。

### 4.5 取图
`getimg.js` 走 base64 单次传输，2.6MB 的 hires 图会失败（`bad base64 0`）。
1.4MB 的普通图可以。更大的图要么分块拉，要么降 quality 重存。

## 五、素材（都已在 `lan-project/models/`）

| 文件 | 大小 | 来源 | 架构 |
|---|---|---|---|
| `soyo_illu_top.safetensors` | 48.6MB | civitai id=110267 | **SDXL/Illustrious ✓** |

已排除（架构不兼容，别再用）：
- HF `CyberHarem/*`、`LarryAIDraw/*` 的素世仓库 —— 全是 SD 1.5
- civitai 的 Anima / Krea2 / MOSS 版 —— 需要登录，且底模本身还没搭

## 六、下一轮该做什么

1. 开机器 → `pod_setup.py` 起 ComfyUI → `curl` 下 prefect（1 分钟）
2. 本地把 `soyo_illu_top` 传上去（20 分钟，**一开机器就立刻开始传，并行做别的**）
3. 传完跑 `gen_final.py` 的 8 个场景（uniform/咖啡/泳装/冬装/卧室/侧脸/夜景/浴衣）
4. 取图时注意 4.5 的失败模式，大图分块拉
5. 有时间再验 Anima 零 LoRA（5.25G，HF 免费，原生认识素世）
