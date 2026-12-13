# 素世 LoRA v1 验证报告

写于 2026-12-13 下午。容器 `jupyter-user-261213042128-4f9a2038`。
本文替代 HANDOVER 第四节待办 1 的旧猜测——旧结论「强度 1.0 压过提示词」不完整，真正原因已定位。

---

## 一、结论速查

| 项 | 结论 |
|---|---|
| **推荐强度** | **0.65**（strength_model = strength_clip = 0.65） |
| 可用区间 | 0.55 – 0.70；0.75 起领口结构开始崩，1.0 校服变青绿、发色漂白 |
| 身份稳定性 | 六场景全部通过（校服/便服/泳装/睡衣/冬装/侧脸），垂眼圆脸短下巴一致 |
| 校服缺陷 | **已解决**，不是强度问题，是负面词没压开衫 |
| 训练素材问题 | 上一轮 pixiv 增量抓错角色，全部不可用（见第四节） |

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

即原 HANDOVER 记的「1.0 压过提示词」属实，但**降到 0.6 并不能自动修好校服**——0.65 时校服仍变米色开衫。

## 三、校服缺陷的真实原因（附图 `shots/uniform_test_grid.jpg`）

隔离测试 6 组，同场景同 seed 只改强度/校服词/负面词：

| 组 | 强度 | 校服词 | 负面 | 结果 |
|---|---|---|---|---|
| U0 | 0（无 LoRA） | strong | 基础 | **灰西装正确**，脸通用 |
| U1 | 0.50 | strong | +米色压制 | 灰西装正确，脸接近 |
| **U2** | **0.65** | **strong** | **+米色压制** | **灰西装正确 + 脸最像素世** ← 采用 |
| U3 | 0.65 | generic | +米色压制 | 灰西装正确，脸偏平 |
| U4 | 0.75 | strong | +米色压制 | 领口崩 |
| U5 | 0.55 | generic | +米色压制 | 灰西装正确，脸接近 |

**关键**：U0 无 LoRA 时西装是灰的 → LoRA 才是把西装推成米色开衫的元凶。但加上米色压制负面词后，0.65 也能拿回灰西装。

### 修好的负面词（必须加）

```
(beige cardigan:1.3), (cream cardigan:1.3), (tan cardigan:1.25),
cardigan, sweater, brown clothes, (beige uniform:1.3)
```

### 修好的正面校服词

```
(haneoka girls' high school uniform:1.5), (grey blazer:1.5), white shirt,
(red necktie:1.35), navy pleated skirt, gold buttons
```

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

**原因**：pixiv 检索用的关键词没锁定 `nagasaki soyo` 角色页，退化成泛搜。增量素材这条路要重走：
1. 用 pixiv 角色标签页 `nagasaki_soyo` 精确取图（URL 形态 `/tags/nagasaki%20soyo/artworks`），不要再泛搜
2. 或走 exhentai UNIUNIAI 那两包的 H@H 直链（`xres=org` 拿原尺寸），65p 素世 + 59p 爱音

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
(blonde hair:1.2), (light brown hair:1.3), pale hair, ash blonde, (washed out colors:1.2),
(beige cardigan:1.3), (cream cardigan:1.3), (tan cardigan:1.25),
cardigan, sweater, brown clothes, (beige uniform:1.3)
```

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
| `tools/gen_lora_test2.py` | 强度阶梯 7 档（端口 8188 旧容器） |
| `tools/gen_scene_test.py` | 六场景身份验证（端口 8189） |
| `tools/gen_uniform_test.py` | 校服隔离测试 6 组（端口 8189） |
| `tools/mk_lora_grid2.py` | 强度阶梯拼图 |
| `tools/mk_scene_grid.py` | 六场景拼图 |
| `tools/mk_uniform_grid.py` | 校服拼图 |
