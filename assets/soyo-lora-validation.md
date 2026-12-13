# 素世 LoRA v1 验证报告

写于 2026-12-13 下午。容器 `jupyter-user-261213042128-4f9a2038`。
本文替代 HANDOVER 第四节待办 1 的旧猜测——旧结论「强度 1.0 压过提示词」不完整，真正原因已定位。

---

## 一、结论速查

| 项 | 结论 |
|---|---|
| **推荐强度** | **0.65**（strength_model = strength_clip = 0.65）；m0.65–1.0 各档身份都稳 |
| 可用区间 | 0.55 – 0.80；0.75 起领口结构开始走样，1.0 发色明显漂浅 |
| 身份稳定性 | 六场景全部通过（校服/便服/泳装/睡衣/冬装/侧脸），垂眼圆脸短下巴一致 |
| **校服缺陷** | **根因是校服词没加权**。`(grey blazer:1.5)` 能修好，**负面词完全无效**（见第三节，已 A/B 验证） |
| 素材增量 | 磁盘上 73 张候选只有 ~5 张能用，凑不到 40；要新素材（见第四节） |

> ⚠️ **重要更正**：本报告第一版把校服问题归因于"负面词没压开衫"，这是错的。
> 后续 2×2 对照实验（P1–P4）证明开衫负面词毫无作用，真正起作用的是校服词权重。
> 旧结论已废弃，以下为修正后版本。

## 二、强度阶梯（附图 `shots/lora_test_grid2.jpg`）

同 seed 777001 / 同提示词 / 832×1216，7 档对照：

| 强度 | 表现 |
|---|---|
| 0.0（无 LoRA） | 灰西装正确，但脸是通用瘦脸尖下巴，不是素世 |
| 0.55 | 脸开始对，发色稳 |
| **0.65** | **脸最像，校服可修回** |
| 0.70 | 与 0.65 接近，发色略浅 |
| 0.75 | 领口结构开始走样 |
| 1.00 | 西装变青绿、发色漂成浅粉，确认过拟合 |

即原 HANDOVER 记的「1.0 压过提示词」属实，但**降到 0.6 并不能自动修好校服**。

### 补充：model / clip 解耦实验（附图 `shots/clip_test_grid.jpg`）

6 组同 seed 920001，只改 strength_model / strength_clip：

| 组 | model | clip | 结果 |
|---|---|---|---|
| C1 | 0.65 | 0.65 | 灰西装正确，发色暖棕 |
| C2 | 0.65 | 0.40 | 同上，发色略浅 |
| C3 | 0.65 | 0.20 | 同上，发色更浅 |
| C4 | 0.80 | 0.40 | 灰西装正确 |
| C5 | 0.80 | 0.20 | 灰西装正确 |
| C6 | 1.00 | 0.30 | 灰西装正确，但发型被改（盘发） |

**结论**：调 clip 强度对校服问题没有影响，六组全是灰西装。说明这个问题不是
「LoRA 的 CLIP 部分压过提示词」造成的，别在这条路上花时间。

## 三、校服缺陷的真实原因（两张图定案）

### 3.1 早期误判（附图 `shots/uniform_test_grid.jpg`）

隔离测试 6 组，当时看起来「加米色压制负面后 0.65 能拿回灰西装」，于是归因到负面词。
**这个归因是错的**——六组其实全都是灰西装，负面词根本没起作用，是别的变量在动。

### 3.2 决定性 A/B（附图 `shots/card_ab_grid.jpg`、`shots/uniweight_grid.jpg`）

先做 4 个种子 × 有/无开衫负面的对照（`card_ab_grid.jpg`）：**8 组全灰西装，负面词零影响**。

再做 2×2 定案（`uniweight_grid.jpg`，统一 seed 910001，只有两个变量）：

| 组 | 校服词 | 开衫负面 | 结果 |
|---|---|---|---|
| P1 | 不加权 `school uniform, grey blazer...` | 无 | **米色开衫** ← 复现 |
| P2 | 不加权 | 有 | **米色开衫** ← 负面没救回来 |
| **P3** | **加权 `(grey blazer:1.5)...`** | 无 | **灰西装** ✓ |
| **P4** | **加权** | 有 | **灰西装** ✓ |

**定案**：修好校服的是**校服词加权**，不是负面词。
LoRA 学到的是「米色开衫」这种近似校服的形态，不加权时它盖过 `grey blazer`；
加权到 1.5 后提示词重新占上风。

### 真正该用的校服正面词（必须加权）

```
(haneoka girls' high school uniform:1.5), (grey blazer:1.5), white shirt,
(red necktie:1.35), navy pleated skirt, gold buttons
```

### 负面词里不要加开衫（实测无效，白占 token）

```
(beige cardigan:1.3), (cream cardigan:1.3), (tan cardigan:1.25), cardigan, sweater
```
这段是上一版的错误建议，删掉。省下的 token 留给内容描述。

## 四、训练素材增量失败（重要）

上一轮 11:15–11:20 抓的 `shots/px_*` 与 `uniuni_soyo_001.jpg`，质检后**几乎全废**（附图 `shots/qc_new_material.jpg` 12 张）：

| 文件 | 实际内容 | 可用 |
|---|---|---|
| px_144254403 | 紫发兔女郎 | 否 |
| px_144215119 | 棕发漫画分镜，非素世 | 否 |
| px_144170806 | 金发双马尾 | 否 |
| px_130867618 / 130867525 | 白蓝发角色 | 否 |
| px_130811987 | 白发角色 | 否 |
| px_130811653 | 蓝泳装，脸被裁 | 否 |
| px_152154809 | 紫发角色；另一张棕发 OL | 否 |
| px_152155073 | 绿发角色 | 否 |
| px_152155168 | 四人合影（非单人） | 否 |
| uniuni_soyo_001 | 棕发小麦色泳装，勉强 | 待定 |

**原因**：这批图不是训练素材抓取，是**作者作品集采样**——上一轮在查 NewtypeWaifu /
NovemberRain / UNIUNIAI 三位作者的出图来源（见 WorkBuddy 会话 `9f64ec89` 14:17 前的记录）。
作者账号覆盖多个角色，所以命中不了素世属正常，不该当训练素材看待。

### 4.1 现成候选池的真实可用量（重要）

盘上其实已有 **73 张带 `長崎そよ` 标签的 pixiv 候选**（`picked.json` 34 + `picked2.json` 40，
去重后 73），其中 **71 张已下载**（`train_raw/` 32 + `train_sfw/` 40），但训练只用了 19 张。

把未用的 52 张全部过了一遍（附图 `shots/train_candidates_unused.jpg` + `shots/train_pick_verify.jpg`），
**只有 5 张够格补进训练集**：

| id | 内容 | 判定 |
|---|---|---|
| 152481851 | 校服唱歌，脸清晰 | 可用 |
| 151742802 | 蓝水手服拿食物 | 可用 |
| 145254122 | 长裙肖像（暗色） | 可用 |
| 137740361 | 女仆装特写 | 可用 |
| 131397315 | 玻璃瓶内坐姿 | 可用 |

其余不可用的原因分布：多角色合影（约 20 张）、脸被遮/背影（约 8 张）、
画风或角色完全跑偏（长角恶魔娘、石膏胸像等，约 10 张）、NSFW 且脸不清晰（约 9 张）。

**结论**：靠盘上存量最多凑到 **24 张**，达不到 40 张的扩训目标。
「扩到 40 张」必须引入新素材，路径二选一：
1. pixiv 角色标签页 `/tags/nagasaki%20soyo/artworks` 重新精确检索（旧候选池就是这条路来的，可行但要人工筛）
2. exhentai UNIUNIAI 两包的 H@H 直链（65p 素世 + 59p 爱音）——**注意 H@H 链接带 `keystamp` 时间戳会过期**，
   上一次抓到的链接（`keystamp=1797132300`）已失效，要回画廊页重新生成

### 4.2 但在扩训之前，先想清楚要不要扩

v1 用 19 张已经能做到：六场景身份稳定、脸型神态准确。剩下的小毛病（发色偶尔偏浅）
是提示词权重问题，不是数据量问题（见第三节）。

**扩训的正当理由**只在两处：① 想减少发色漂移；② 想上 dim 128 提高细节上限。
如果只是日常出图，24 张 + 现有配方已经够用，不必为了凑数塞进多角色或低质图——
那反而会污染角色特征。

现有可用素材仍是 `train_final/` 的 38 个文件（19 对图+caption），与 v1 训练时一致。

## 五、可直接用的配置

```
底模      kohaku-xl-epsilon-rev2.safetensors
VAE       sdxl_vae.safetensors（必须外挂，底模自带会整片金黄）
LoRA      soyo_kohaku_v1-step00001600.safetensors
强度      0.65 / 0.65（model / clip）
CLIP skip 2（CLIPSetLastLayer stop_at_clip_layer = -2）
采样      euler_ancestral + karras / cfg 5.5 / 28 步
尺寸      832×1216 竖 or 1216×832 横
```

### 正面骨架

```
nagasaki soyo, 1girl, solo, long hair, wavy hair, (brown hair:1.45),
blue eyes, (tareme:1.2), parted bangs, round face, short chin,
[服装], [场景],
fine lineart, flat coloring, soft gradient shading, layered iris gradient,
detailed eyes, banded hair highlights, natural skin tone,
neutral lighting, even lighting, (correct exposure:1.2)
```

### 负面骨架

```
(worst quality, low quality:1.4), lowres, bad anatomy, bad hands, extra digits,
missing fingers, watermark, signature, text, jpeg artifacts, oversaturated,
plastic skin, 3d, cgi, (global color cast:1.4), (monochrome:1.3),
(overexposed:1.5), tinted skin, (deformed face:1.2), cross-eyed, old, mature female,
(blonde hair:1.2), (light brown hair:1.3), pale hair, ash blonde, (washed out colors:1.2)
```

注意：**不要**再往里加 `(beige cardigan:1.3)` 那串——A/B 实测对校服无效，纯粹浪费 token。
校服问题靠正面词加权解决。

### 穿校服时追加的正面词（关键，必须带权重）

```
(haneoka girls' high school uniform:1.5), (grey blazer:1.5), white shirt,
(red necktie:1.35), navy pleated skirt, gold buttons
```

校服词不加权 → LoRA 学到的米色开衫形态会盖过 `grey blazer`（P1/P2 组复现）。
加权到 1.5 → 提示词重新占上风（P3/P4 组）。这是整份报告里最实用的一条。

## 六、标签正统性（用 danbooru-tags CLI 验证）

装了 `danbooru-tags` 技能后核过，正文骨架用的都是 Danbooru 真实标签：

| 标签 | 帖子数 | 来源 |
|---|---|---|
| `nagasaki_soyo` | 5529 | character，exact |
| `long_hair` | 5327932 | exact |
| `wavy_hair` | 113680 | exact |
| `brown_hair` | 1903938 | exact |
| `blue_eyes` | 2305877 | exact |
| `pleated_skirt` | 530153 | exact |
| `tareme` | 39890 | general 回退，但确为垂眼正统标签 |
| `grey_blazer` | 220 | general 回退，量太小 |
| `red_necktie` | 74932 | general 回退 |

**修正**：原先把垂眼写成自然语言 `blue drooping eyes`，改成 `tareme` 更准（已生效，六场景垂眼一致）。
`haneoka girls' school uniform` 在库里查不到，靠 `school uniform + grey blazer + red necktie + navy pleated skirt` 组合替代。

## 七、复现脚本

| 脚本 | 用途 |
|---|---|
| `tools/gen_lora_test2.py` | 强度阶梯 7 档（旧容器 8188） |
| `tools/gen_scene_test.py` | 六场景身份验证 |
| `tools/gen_uniform_test.py` | 校服隔离测试 6 组 |
| `tools/gen_clip_test.py` | model/clip 解耦 6 组 |
| `tools/gen_card_test.py` | 开衫负面 4 种子 A/B 8 组 |
| `tools/gen_uniweight_test.py` | 校服加权 × 负面 2×2 定案 |
| `tools/mk_lora_grid2.py` / `mk_scene_grid.py` / `mk_uniform_grid.py` | 对应拼图 |
| `tools/mk_clip_grid.py` / `mk_card_grid.py` / `mk_uniw_grid.py` | 对应拼图 |
| `tools/mk_unused_grid.py` / `mk_pick_verify.py` | 候选池质检拼图 |

## 八、实验方法论备忘

这一轮返工过一次，值得记下来：

1. **一次只动一个变量**。第一版把「强度 + 校服词 + 负面词」三样一起改，
   结果把功劳记在了负面词上。后来拆成 2×2（只两个变量）才定案。
2. **对照组必须是「症状能复现」的那组**。如果对照组本身就没病，后面所有差异都是噪声。
   P1 组专门用不加权校服词，就是为了把米色开衫复现出来当基准。
3. **看单张容易过拟合到种子**。同一提示词换 4 个种子，8 张里全灰西装，
   才敢说「负面词无影响」。
4. 拼图命名带组号和参数（`P1_plain_noCardNeg`），比截图凭记忆对上号可靠得多。
