# AMD 机器生命周期与开机器流程

写于 2026-12-13 15:20。**每台机器只有 1 小时寿命**，这是所有工作的前提约束。

---

## 一、核心事实

| 项 | 值 |
|---|---|
| 寿命 | **1 小时**，到点销毁，磁盘全丢 |
| 唯一能出图的镜像 | 教程 `Text-to-Video with ComfyUI (API Mode)` |
| 镜像里预装 | `/workload/ComfyUI`（完整仓库，0.18.1）、torch 2.10 ROCm、torchvision 0.25 |
| 镜像里**没有** | 模型权重（`models/` 目录全空）、ComfyUI 进程 |
| 需要自己装 | 模型 3 件套 + 起服务，约 6-8 分钟 |

**教训**：`/oneclick` 里那些 FLUX / LLM 模型模板会起 pod 但**不含 ComfyUI**，
只有教程镜像有。别点 `Launch`，点教程页的 `Request Notebook`。

## 二、开机器（全自动，不用手工点）

控制台流程已经逆出来了，两个接口：

```
POST /launch                       # 教程页的 Request Notebook
  body: {"workshop_type": "tutorial-t2v-comfyui-api-mode-instinct",
         "entry_point": "tutorials", "passcode": ""}
  → {"url": ".../lab/tree/inference/t2v_comfyui_api_mode_instinct.ipynb?token=XXX",
     "workshop_type": "..."}

POST /launch_with_notebook         # oneclick 页的 Launch（不含 ComfyUI，别用）
  body: {"notebook_url": "https://huggingface.co/<repo>/<file>.ipynb"}
  → {"launching": true, "pod_name": "jupyter-user-..."}
```

**重要**：`/launch` 返回的 URL 里带 `?token=`。这个 token 是 Jupyter 的鉴权令牌，
**比 cookie 可靠得多**——cookie 会话会在容器运行一段时间后失效，
表现为 `/api/kernels` 报 `NetworkError` 而 `/api/status` 仍 200。

### 脚本调用（在 notebooks.amd.com 页面里执行）

```powershell
# 页面里发 /launch，拿 token
node tools\cdp.js <tabId> tools\amd_launch_comfy.js x 40000
```

## 三、接进容器

```powershell
# 1. 把标签页导到 pod 的 api/status（任意 pod 下的页面都行，不需要 Lab 渲染成功）
#    然后注入 token 版通道
node tools\cdp.js <tabId> tools\nb-inject4.js "<token>" 60000
#    → ok kid=<kernel-id>

# 2. 跑脚本
node tools\nb-run.js <tabId> tools/pod_setup.py 900 600000
```

### 三个注入器的区别（踩过的坑）

| 文件 | 依赖 | 什么时候用 |
|---|---|---|
| `nb-inject2.js` | JupyterLab 前端已渲染 | 页面正常时最省事 |
| `nb-inject3.js` | 无 token，靠 cookie | cookie 还有效时 |
| **`nb-inject4.js`** | **token 鉴权 + fetch（非 XHR）** | **推荐**，cookie 失效也能活 |

**坑**：这个环境里 **XHR 会莫名其妙失败**（`xhr error`），
同样的请求换成 `fetch` 就通。`nb-inject4.js` 已全部改用 fetch。

## 四、一键装环境

```bash
# 容器内
GH_TOK=<token> python3 pod_setup.py
```

做三件事：装依赖（排掉 torch 系）→ 并行下 3 个模型 → 起 ComfyUI 到 8189。
约 6-8 分钟（HF 直连 50-100MB/s）。

## 五、时间预算（1 小时怎么用）

| 阶段 | 耗时 | 累计 |
|---|---|---|
| 点 Request Notebook → pod 可访问 | 1-2 min | 2 |
| 注入 kernel 通道 | 10 s | 2 |
| `pod_setup.py` 装依赖 + 下模型 + 起服务 | 6-8 min | 10 |
| 出图（每张 2.5 s） | 视数量 | 12 |
| **留给验证/调参的空窗** | **约 45 min** | |

**所以**：不要在同一台机器上先摸索再干活。开机器前就把脚本写好，
起来直接跑，中间不要人工介入。

## 六、已知故障模式

| 现象 | 原因 | 处理 |
|---|---|---|
| `/lab` 白屏、body 为空 | 前端没渲染起来 | 别管，改用 `/api/status` 页面 + token 注入 |
| `/api/kernels` NetworkError | cookie 会话失效 | 换 `nb-inject4.js` + token |
| `/api/kernels` 200 但 `?token` 也失败 | 容器资源耗尽/dying | 没救，等它销毁开新的 |
| 点 Stop Session 后 `/launch` 仍返回旧 pod | 销毁是异步的 | 等 30-60 s 再 launch |
| `pip install` 动 torch 导致 CUDA 不可用 | 覆盖了 ROCm 版 | 必须排掉 torch/torchvision/torchaudio |

## 七、`/launch` 返回旧 pod 的坑

刚点完 Stop Session 就调 `/launch`，会拿回**同一个还活着的 pod**（销毁是异步的）。
判断方法：看返回 URL 里的 `jupyter-user-<时间戳>` 是否和当前一致。
不一致才是新机器。
