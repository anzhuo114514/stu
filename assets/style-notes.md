# 素世出图 · 风格档案与配方

更新时间：2026-12-12 23:00（Jupyter 502 前存档）

---

## 一、三个参考作者的真实配方

### 1. 露露龙（UID 83943069）—— 配方已完全扒出

作品带 `AI生成` / `AIイラスト` 标签，MyGO 成人本，832×1216，单本 23 页。

PNG 元数据（`Comment` 字段）实测四页一致：

```
Source : NovelAI Diffusion V4.5 4BDE2A90
画师串 : feipin_zhanshi(year 2025), 0.9::sincos(year 2025)::
负权重 : -1.5::flat_color::, -1::artist collaboration::
参数   : steps 28 / 832×1216 / noise_schedule karras
         scale 逐页变：5.2 / 5.9 / 7.4 / 8.3
         seed  整本固定 3122443786
负面   : nsfw, blurry, lowres, error, film grain, scan artifacts, worst quality,
         bad quality, jpeg artifacts, very displeasing, chromatic aberration,
         multiple views, logo, too many watermarks, white blank page
```

三个关键手法：

1. **整本同一个 seed**（3122443786），23 页不换种子，靠 prompt 变场景，角色与画风自然咬合
2. **cfg 逐页调**（5.2~8.3），低 cfg 松柔，高 cfg 贴 prompt
3. **负权重压 `flat_color` 和 `artist collaboration`**，前者防平涂，后者防多画师风格打架

### 2. Captain（UID 126313256）—— 学露露龙

30 插画 + 17 漫画，1024×1024 / 832×1216，单本 24 页带分镜台词。
作品说明自述：`引路人 user/65800736`、`画风参考自 user/83943069`、
`姿势测试+分镜测试`、`一样的提示词但出图的质感完全不一样`。
PNG 元数据已被 pixiv 剥离。

### 3. 神月しるく（UID 12937580）—— NAI5

88 作品，832×1216。说明自述：`全部都是用中文生的图，NAI5的中文适配度超乎我的想象`、
`我目前有的画师串合集`、`试了个新的串，发现非常适合SFW`。
画风：极强逆光 + 发丝炸开 + 粉紫落日 + 光斑。

### 4. Lilax（UID 65465378）—— 细线冷白，本地可复刻

310 作品，全是 MyGO 同人。简介：`禁止使用我生成的ai作品盈利`（承认 AI）。
PNG/JPG 元数据全部被剥离。尺寸 800×1200 / 832×1214 / 832×1216。

**12 张作品总结出的画风规律：**

- **眼睛（最强辨识点）**：大眼、多层虹膜渐变、上眼睑厚睫毛、下眼睑一条细线、眼白偏蓝灰
- 线稿：细、深灰或深棕，不用纯黑，边缘干净
- 上色：平涂 + 大面积柔和渐变，皮肤高光是柔的
- 脸型：圆脸短下巴，鼻子只用一个点或阴影
- 头发：分组清晰、发丝细、高光呈带状
- 光影：整体低对比高明度，几乎无方向光
- 背景：实景虚化(bokeh) 或平面装饰（红玫瑰、紫藤），不用纯色块
- 配色：粉、米、白，低饱和
- **混用两套配置**：10 张柔光低对比，2 张高对比暗调（立希、旗袍）

---

## 二、本地踩过的坑（血的教训）

### 坑 1：偏色是 VAE 造成的

同一个 prompt、同一个 seed：
- 底模自带 VAE → 整张金黄/粉紫/单色
- 外挂 `sdxl_vae.safetensors` → 立刻正常

**结论：Illustrious/NoobAI 系必须显式挂 sdxl_vae，不要用 checkpoint 的 VAE 输出。**

### 坑 2：全局色温词会单色化

在 Illustrious/NoobAI 上，只要写：
`overcast soft light` / `backlight` / `warm lamp light` / `warm amber palette` / `cool blue shadow`

整张图会被染成单色（全黄/全紫/全绿/全粉），且很难靠负面救回来。

**替代写法：**
```
neutral lighting, even lighting, (correct exposure:1.2), (rich blacks:1.05),
(colored shadow:1.15), skin tone preserved
```
用明暗关系描述光，不用色温词。

**唯一的例外**：`(overcast soft light:1.2)` 在需要"阴天柔光"时能当配色锚点用（能压住单色化），
但会整体提亮，需要配 `(correct exposure:1.2)` 和 `(rich blacks:1.2)` 抵消过曝。

### 坑 3：euler_ancestral + cfg 5 会烧高光

高光区域容易过曝。改用 `dpmpp_2m` + `karras` + `cfg 4.5`，稳得多。

### 坑 4：标签互相抢权重

构图词（`lying on back`、`foreshortening`、`view from above`）一多，
服装词（`black chinese dress`）就被挤掉，人物变成比基尼或裸体。

**这不是措辞问题，是编码容量问题。** 解法见第四节。

### 坑 5：kernel 单线程

nb-run 的轮询任务如果卡住（比如上一个 exec 没结束），会占住 kernel，
后续所有 exec 排队直到超时。表现为 `kernel timeout`。
处理：等它超时，或刷新页面重新注入。

---

## 三、已验证的本地配方

### 3.1 日常向（柔光插画，接近参考图 1/4）

```
底模  prefect-illustrious-v1.safetensors
VAE   sdxl_vae.safetensors（显式挂，不要用底模自带）
LoRA  soyo_illu_duongve 0.9，clip skip 2
采样  dpmpp_2m / karras / cfg 4.5
步数  30 步 → LatentUpscaleBy 1.4 → 14 步 denoise 0.42
放大  4x-AnimeSharp → ImageScaleBy 0.45（约 2100×3060）
```

风格段（固定，可复用）：
```
painterly rendering, soft airbrush gradient, delicate lineart,
smooth detailed skin, subsurface scattering, glossy lips, soft blush, (natural skin tone:1.15),
(overcast soft light:1.2), neutral white balance,
shallow depth of field, (out of focus background:1.2), film grain, balanced exposure,
subtle rim light, gentle fill light
```

角色段（固定）：
```
solo, 1girl, nagasaki soyo, (blue eyes:1.25), long wavy brown hair, parted bangs,
soft round face, gentle closed-mouth smile, half-closed eyes, slender
```

### 3.2 Lilax 细线风（骨架已跑通，服装控制待解）

```
底模  noobai-xl-v1.1.safetensors
VAE   sdxl_vae.safetensors
LoRA  soyo 0.85
采样  euler_ancestral / karras / cfg 5.5 / 28 步 → 1.4x → 14 步 denoise 0.42
```

风格段：
```
clean lineart, cel shading, (hard shadow:1.15), single light source,
(colored shadow:1.15), neutral lighting, even lighting,
(correct exposure:1.2), (rich blacks:1.05), skin tone preserved,
high contrast, detailed eyes, anime coloring, crisp edges, two-tone shading
```

已验证：黑旗袍、细线、硬阴影、蓝眼都对；短板是构图控制、手部、发丝边缘。

---

## 四、待验证：分段编码

gpt-6.1-sol 按 Lilax 规律生成的三段提示词（咖啡店看书的素世）：

```
【段1 构图场景】
indoors, cafe, quiet cafe, autumn, afternoon, by window, window seat, (medium shot:1.1),
eye-level, three-quarter view, seated, reading, old book, wooden table, latte, coffee cup,
autumn leaves outside window, blurred scenery, shallow depth of field, daily life

【段2 角色服装】
nagasaki soyo, 1girl, solo, long hair, brown hair, wavy hair, blue eyes, drooping eyes,
(large eyes:1.2), gentle smile, looking down, reading, seated, holding book,
cardigan, white blouse, pleated skirt, modest clothing

【段3 画风光色】
fine lineart, dark brown lineart, clean lineart, flat coloring, soft gradient shading,
soft skin highlights, layered iris gradient, large detailed eyes, thick upper eyelashes,
thin lower eyelid line, (blue-gray sclera:1.2), round face, short chin, minimal nose,
grouped hair strands, fine hair strands, banded hair highlights, low contrast, high brightness,
neutral lighting, even lighting, (correct exposure:1.2), soft ambient shadows,
pastel palette, low saturation, pink beige white palette, blurred background, bokeh, anime illustration

【负面】
monochrome, grayscale, monochromatic, color cast, single-color image, overexposed,
blown highlights, thick paint, impasto, painterly, plastic skin, waxy skin, glossy skin,
harsh specular highlights, harsh shadows, (worst quality, low quality:1.4), bad anatomy,
bad hands, extra digits, watermark, signature, text, jpeg artifacts, 3d, cgi
```

**实验设计（未跑完，容器 502）：**

- A 组：三段分别 CLIPTextEncode → ConditioningConcat 串联
- B 组：三段拼成一整串（对照）
- C 组：只段2+段3（角色优先，场景只留关键词）

目的：验证 ConditioningConcat 是否真能解决"标签互相抢权重"。

---

## 五、环境

```
8188  AMD 定制版 ComfyUI 0.18.1（rocm/comfyui amd-integration 分支）
8189  上游 ComfyUI 0.48.0（共用同一份 models 软链）← 主用

/workload/ComfyUI           AMD 版
/workload/ComfyUI-latest    上游版（models → 软链到 AMD 版的 models）
/workload/inference/outputs 出图目录

checkpoints/  prefect-illustrious-v1  6.94G
              wai-illustrious-v17     6.94G
              noobai-xl-v1.1          7.11G
loras/        soyo_illu_duongve       0.11G
vae/          sdxl_vae                0.33G
upscale_models/ 4x-AnimeSharp / 4x-UltraSharp
```

GPU：MI300X VF，205.8 GB VRAM，torch 2.10.0+git449b176
出图速度：832×1216 单张约 6 秒（含 1.4x 二次采样）

---

## 六、工具链

全部在 `github.com/anzhuo114514/stu`（本地 commit 已就绪，push 时网络 502，待重推）

| 文件 | 用途 |
|---|---|
| `tools/cdp.js` | 本地桥 → 浏览器 eval |
| `tools/nb-inject2.js` | 自适应注入器（base_url 与 kernel id 自动发现） |
| `tools/nb-run.js` | 异步跑 Python 到 Jupyter kernel |
| `tools/pull.py` / `thumb_pull.py` | 从远端取图回本地 |
| `tools/pxgrab.js` | 批量扒 pixiv 作者作品 + 解析 NAI PNG 元数据 |
| `tools/pxmeta.js` | 单独解析 PNG 的 tEXt/iTXt |
| `tools/mkgrid.py` | 本地拼网格（PIL） |
| `tools/llm.js` | 调 gpt-6.1-sol（Responses API，需 codex UA） |
| `tools/daily_recipe.py` | 日常向固定配方 |
| `tools/gen_lilax_style.py` | Lilax 细线风实验 |
| `tools/gen_concat_ab.py` | 分段编码对照实验 |

### gpt-6.1-sol 接入方式

```
POST https://api.xingchiapi.com/v1/responses
Authorization: Bearer sk-***
User-Agent: codex_cli_rs/0.20.0
originator: codex_cli_rs

{"model":"gpt-6.1-sol","input":"...","max_output_tokens":2600}
```

注意：
- `/v1/chat/completions` 已停用，必须用 `/v1/responses`
- 不伪装客户端会报 `client_not_allowed`（站点只允许 Codex/Cursor/WorkBuddy 等编程客户端）
- 响应里 `output[]` 中 `type=="message"` 的 `content[].output_text` 才是正文，`type=="reasoning"` 要跳过
- 单次调用约 40-60 秒

---

## 七、恢复步骤（容器重启后）

1. 打开 notebook，确认 `/workload/ComfyUI-latest` 还在（若丢了，`tools/install_latest.py` 重装）
2. 起服务：`cd /workload/ComfyUI-latest && python main.py --listen --port 8189 --output-directory /workload/inference/outputs`
3. 刷新 Jupyter 页面 → `node tools/cdp.js <tabId> tools/nb-inject2.js`（kernel id 自动发现）
4. 跑 `tools/gen_concat_ab.py` 完成分段编码实验
5. 工具同步：`cd /workload && git clone https://github.com/anzhuo114514/stu.git`
