# 新会话启动包（读这一个文件即可接手）

> 目的：避免长会话上下文膨胀撞 TPM 限流。
> 新会话说「读 START-HERE.md 继续素世出图项目」即可，不需要背历史。

---

## 一句话现状

素世 LoRA 出图流程已跑通并验证，配方在 `assets/recipe-v2.md`。
模型资产全部存在 GitHub，任何时候可重建。**待办是提升构图质量，不是调参。**

## 第一步：拉仓库

```powershell
cd C:\Users\minec\Desktop
git clone https://github.com/anzhuo114514/stu.git stu-work 2>$null
# 或本地已有：cd C:\Users\minec\Desktop\lan-project\stu-sync && git pull
```

## 第二步：下载模型（Release，直链，无需登录）

```powershell
$rel = "https://github.com/anzhuo114514/stu/releases/download"
# 社区版素世 LoRA（dim8，推荐用这个，别用自训的 dim64）
curl -L -o soyo_illu_top.safetensors "$rel/soyo-assets-v2/soyo_illu_top.safetensors"
# 自训版（效果差，仅备查）
# "$rel/soyo-lora-v1/soyo_kohaku_v1-step00001600.safetensors"
```

底模从 HF 直接下（容器里 `curl`，1 分钟）：
```
https://huggingface.co/goofyai/Prefect_illustrious/resolve/main/prefect_illustrious_xl_v1.fp16.safetensors
https://huggingface.co/stabilityai/sdxl-vae/resolve/main/sdxl_vae.safetensors
```

## 第三步：读这两个文档就够

| 文件 | 内容 |
|---|---|
| `assets/recipe-v2.md` | **完整出图参数**（底模/采样/hires/正负提示词） |
| `assets/amd-pod-lifecycle.md` | 开机器流程、接容器、时间预算、故障模式 |

其余文档按需查：
- `assets/community-research.md` — 社区模型生态、为什么 dim64 不行
- `assets/soyo-lora-validation.md` — v1 LoRA 的详细验证（含已推翻的旧结论）
- `assets/style-notes.md` — 画风配方（露露龙的 NAI 元数据等）
- `HANDOVER.md` — 项目总览

## 关键结论速查（别再重新验证）

1. **别用自训 LoRA**。dim 64 学过头，会把灰西装推成米色开衫。用社区版 `soyo_illu_top`（dim 8）。
2. **底模用 prefect-illustrious**，不要 kohaku。
3. **采样 dpmpp_2m / cfg 4.5**，不要 euler_ancestral / cfg 5.5（会烧高光）。
4. **必须挂 hires**：LatentUpscaleBy 1.4 → 14 步 denoise 0.42。
5. **prefect 不挂 LoRA 也能出素世脸**——LoRA 是稳定器，不是必需品。
6. 容器 1 小时寿命，`pod_setup.py` 一键装环境。大文件让容器自己 `curl`，别走 kernel 上传。

## 挖到的新东西（下一步最该试）

`assets/nai-v5-recipe-found.md` —— 从 pixiv 作品 151527196 的 PNG 元数据里挖到
**NovelAI V5 的完整配方**，含 6 个 Danbooru 画师标签的加权串。

要点：
- NAI V5，`k_euler_ancestral` / karras / **scale 4.0** / 28 步（scale 比 SDXL 低很多）
- 画师串是 `artist:yoneyama_mai` 这类 **Danbooru 画师标签**，不是 NAI 私有标签
  → **理论上能直接搬到 Illustrious 上用**
- 风格块用大量负权重：`-2::limited palette::`、`-5::smooth lines, messy background::`
- 文档里有改写后的 SDXL 版提示词（未验证）

**命中率提醒**：同一批 5 张只有 1 张留了元数据（1/5）。想批量捡漏得筛大量作品，
且必须挑原图仍是 `.png` 的，`.jpg` 结尾的基本没戏。
exhentai 那边已确认全被剥，不用再花时间。

工具：`tools/px_harvest.js <tabId> "id1,id2"` 一条命令搞定抓取+下载+解析。
技巧：pixiv 作品页 curl 会被 Cloudflare 拦，但 `i.pximg.net` 直链能 curl，
必须带 `Referer: https://www.pixiv.net/` 并走 socks5 代理。

## 已知未完成

- 8 场景正式批次（`tools/gen_final.py` 里已写好：校服/咖啡/泳装/冬装/卧室/侧脸/夜景/浴衣）
- Anima 底模验证（5.25G，HF 免费，原生认识素世，可能画质再上一档）
- **NAI V5 画师串在 Illustrious 上的效果**（最有希望提升画质的一条）
- 构图质量还没到位（用户反馈"不好看"，问题在构图编排不是参数）

## 上下文纪律（重要）

上个会话因为上下文膨胀撞了 TPM 限流（19 万 token）。新会话请保持：

- 读图每轮最多 1 张，看完写结论
- 工具输出加 `| Select-Object -Last 20` / `head -c 500`
- 大 JSON 写文件再 `grep`，不打印全文
- 多步操作合并进一次 pwsh 调用
- 长任务分段，每段产出写进仓库
