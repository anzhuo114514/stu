# stu

lan-browser-bridge 的中转仓：远程机器从这里拉工具脚本，避免每次手传。

## tools/
- `cdp.js` / `nb-run.js` / `nb-inject2.js` —— 本地桥 → 浏览器 → Jupyter kernel 的通道
- `pull.py` / `thumb_pull.py` / `setpull.py` —— 从远端把图取回本地（缩略 + 分块）
- `b64chunk.py` / `b64thumb.py` —— base64 分块读取
- `daily_recipe.py` —— 素世日常向出图配方（固定，只换 scene）
- `gen_ab_v4.py` —— 多场景 A/B 网格
- `dl_models.py` / `dl_play.py` —— 模型批量下载
- `workload_comfy.py` —— /workload/ComfyUI 启停与体检
- `probe_nodes.py` —— ComfyUI 节点枚举探测
- `zh_cn.py` —— Jupyter 汉化
- `assets/models-manifest.json` —— 模型直链与已验配方

## 一键重建（新容器，约 10-12 分钟）

```bash
cd /workload && git clone https://github.com/anzhuo114514/stu.git stu && bash stu/bootstrap.sh
```

装完：ComfyUI 0.48 在 8189，模型 21G（prefect / noobai / soyo LoRA / sdxl_vae / 4x 放大），出图在 `/workload/inference/outputs`。

## 远端用法
```bash
cd /workload && git clone https://github.com/anzhuo114514/stu.git _
bash _/tools/xxx.py
```

## 配方要点
- 底模 prefect-illustrious-v1，LoRA soyo 0.9，clip skip 2
- 采样 dpmpp_2m / karras / cfg 4.5 / 30 步 → latent 1.4x → 14 步 denoise 0.42
- `(overcast soft light:1.2)` 是配色锚点，删掉整张会染成单色
- 负面必须压 `global color cast / duotone / magenta cast`
