# 挖到的宝：NovelAI V5 完整配方

写于 2026-12-13 19:30。来源：pixiv 作品 `151527196`（作者 UID 108649194），
PNG 元数据完整保留（大多数作者会剥，这张是漏网的）。

---

## 一、为什么这条有价值

1. **是 NAI V5**，比 `style-notes.md` 里记的 V4.5 新一代
2. **画师串是 Danbooru 画师标签**（`artist:yoneyama_mai` 这种），
   **不是 NAI 私有标签** —— 意味着能直接搬到 Illustrious / NoobAI 上用
3. 带了完整的负权重写法（`-5::smooth lines, messy background::`），这是 NAI 语法特色

## 二、原图的完整参数

```
Source   : NovelAI Diffusion V5 657484A5
sampler  : k_euler_ancestral
schedule : karras
steps    : 28
scale    : 4.0        ← 注意，不是 5-7，NAI V5 用低 scale
seed     : 406093825
size     : 1216 x 832（横）
```

## 三、完整 prompt（照抄）

```
[<artist> 0.6::artist:min_(120716) ::, 0.2::artist:kaiaik_(zheliakaina)::,
 0.4::artist:rolua::, 0.8::artist:nueegochi::, 0.9::artist:yoneyama_mai::,
 0.7::artist:sixii:: </artist>,
 <style> year 2025, 3::clean lineart::, stunning composition, -2::limited palette::,
 -1::simple background::, -3::highly finished, text::, -5::smooth lines, messy background::,
 2::handwritten::, 2::messy draft::, 2::messy lines::,
 8::best quality, absurdres, very aesthetic, detailed, masterpiece::,
 sharp lineart, detailed sketch style, retro art style, vintage effect, film grain, noise,
 chromatic aberration, flat shading, graphic design style, muted colors, desaturated,
 vintage color palette, very aesthetic, masterpiece, no text </style>,
 solo, 0.7::close-up::, artist:chen_bin, year_2025, nagasaki_soyo,
 transparent background, very aesthetic, masterpiece, no text
```

## 四、完整 UC（负面）

```
lowres, artistic error, film grain, scan artifacts, worst quality, bad quality,
jpeg artifacts, very displeasing, chromatic aberration, dithering, halftone,
screentone, multiple views, logo, too many watermarks, negative space, blank page,
lowres, bad_anatomy, bad_hands, missing_fingers, extra_digit, worst_quality,
low_quality, jpeg_artifacts, signature, watermark, username, text, error,
multiple_girls, 2girls, extra_person, cropped, out_of_frame, deformed_feet
```

## 五、怎么用在本地 SDXL 上

NAI 的 `<artist>` / `<style>` 分区语法 ComfyUI 不认，要**改写**：

```
[改写后正面]
artist:min_(120716), artist:kaiaik_(zheliakaina), artist:rolua,
artist:nueegochi, artist:yoneyama_mai, artist:sixii, artist:chen_bin,
nagasaki soyo, solo, close-up, year 2025,
clean lineart, sharp lineart, detailed sketch style, retro art style, vintage effect,
flat shading, graphic design style, muted colors, desaturated, vintage color palette,
(very aesthetic, masterpiece, absurdres:1.2), no text

[改写后负面]
(limited palette:1.3), simple background, highly finished, text, smooth lines,
messy background, lowres, artistic error, film grain, scan artifacts,
worst quality, bad quality, jpeg artifacts, very displeasing, chromatic aberration,
halftone, screentone, multiple views, logo, watermark, negative space, blank page,
bad anatomy, bad hands, missing fingers, extra digit, signature, username,
multiple girls, 2girls, extra person, cropped, out of frame, deformed feet

[参数]
prefect-illustrious-v1 + sdxl_vae
dpmpp_2m / karras / cfg 5.0-5.5 / 30 步（SDXL 上比 NAI 的 4.0 要高一些）
832×1216 或 1216×832
```

**没验证过**，这是下一步最该试的东西。画师标签在 Illustrious 系上应该能被识别
（Danbooru 画师标签是 Illustrious 训练数据的一部分）。

## 六、命中率实况（重要，别抱太大期望）

同一批次扒了 5 张近期 AI 素世作品：

| 作品 id | 结果 |
|---|---|
| 151527196 | **HAS-META**（NAI V5 完整元数据）← 就是本文这张 |
| 131712990 | no-meta（已剥） |
| 127645891 | no-meta（已剥） |
| 133586401 | not-png（转码成 jpg/webp，元数据没了） |
| 126182630 | not-png（同上） |

**命中率约 1/5**。想批量捡漏得筛大量作品，
且优先挑「原图仍是 PNG」的（https://i.pximg.net/img-original/...png），
`.jpg` 结尾的基本没戏。

## 七、工具链（已写好，可直接复用）

| 文件 | 用途 |
|---|---|
| `tools/px_harvest.js` | 一条命令：浏览器抓原图 URL → curl 下载 → 解析 PNG 元数据 |
| `tools/inspect_lora.py` | 读 safetensors 头部判断架构（SD1.5/SDXL/DiT） |

用法：
```powershell
# 先从 pixiv 标签页拿到作品 id 列表，然后
node tools/px_harvest.js <tabId> "id1,id2,id3"
# 结果写 .px-raw/，有元数据的会存 meta_<id>.json
```

**关键技巧**：pixiv 作品页 curl 直连会被 Cloudflare 拦（返回 215 字节），
但 `i.pximg.net` 直链可以 curl —— 必须带 `Referer: https://www.pixiv.net/`，
并走本地 socks5 代理（`-x socks5h://127.0.0.1:10808`）。

## 八、exhentai 那边的情况

之前已查过四个素世画廊（NewtypeWaifu / NovemberRain / UNIUNIAI），
**元数据全被剥**，且 exhentai 只发 webp 转码（无 RIFF 元数据）。

唯一有价值的是 UNIUNIAI 的 H@H 直链带 `xres=org` 能拿原尺寸 JPG，
但 JPG 也没有 EXIF/COM 段。**exhentai 不是捡元数据的好地方。**

结论：**pixiv 的原图 PNG 才是唯一有希望的方向**，且命中率低，属于碰运气。
