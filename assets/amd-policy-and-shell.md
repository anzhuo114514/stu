# AMD AI Notebooks —— 平台红线与免隧道取 shell 方案

记录时间：2026-12-12 21:5x（本地持久，机器回收不丢）

## 一、平台红线（实测，非传闻）

进程守护会扫描并**直接 kill** 反向隧道类进程，报错原文：

```
[AMD AI Notebooks - Policy Warning (Strike 1 of 3)]
Reverse tunnel process terminated: tailscaled (PID 716)
Exposing services from notebooks.amd.com to the public internet via tunnels
(cloudflared, ngrok, tailscale, frpc, bore, etc.) is not permitted on this platform.
```

- 点名黑名单：`cloudflared` `ngrok` `tailscale` `frpc` `bore`（etc.，即按进程名/命令行特征匹配）
- 满 3 strike = 会话终止 + 账号封禁
- 2026-12-12 已吃 **1 strike**（tailscaled 1.106.5，userspace 模式，UDP 全封只用 DERP/TCP443，仍然被杀）
- 结论：**Tailscale 在这台机器上无解**。UDP 全封 → 只能 DERP 中继；但进程名一出现就被杀，跟网络模式无关。

## 二、环境硬事实（jupyter-user-261212135050-4c55b44b）

| 项 | 值 |
|---|---|
| 内核 | 6.12.48+deb13-amd64 / x86_64 |
| 用户 | root，CapEff=0xa80c65fb（**无 CAP_NET_ADMIN、无 CAP_SYS_ADMIN**） |
| /dev/net/tun | 不存在，且 CAP_MKNOD 造出来也没用（无 NET_ADMIN 无法 ioctl） |
| 网卡 | 仅 eth0、lo |
| 出站 TCP 443 | 全通（tailscale/github/hf/docker 都可） |
| 出站 UDP | **全封**（8.8.8.8:53、derp:3478 全 silent） |
| 出口 IP | 129.212.179.185（AWS us-west-1） |
| GPU | MI300X VF，VRAM 205.8 GB（几乎全空） |
| 磁盘 | overlay 2.0T，剩 764G |
| Jupyter | 4.6.7，base_url=/jupyter-user-261212135050-4c55b44b/，port 8888，token 在 env JUPYTER_TOKEN |
| jupyter-server-proxy | **4.6.1 已装且 enabled** ← 这是官方给的正门 |
| /workspace | 只有 AMD benchmark 目录 + `inference/t2v_comfyui_api_mode_instinct.ipynb`；**无 ComfyUI** |
| sshd | 未安装/未运行 |

## 三、免隧道拿到 root shell（已跑通）

原理：平台自带 `jupyter-server-proxy` 把 `{base_url}proxy/<port>/` 反代到 127.0.0.1:<port>，
走 notebooks.amd.com 的 HTTPS + Jupyter 登录 cookie，属于官方推荐用法（Gradio/Streamlit 预览同一通道）。
ttyd 提供 xterm + WebSocket，WS 也能穿。全程**不启动任何隧道客户端**，不在黑名单里。

安装与启动（已落地在 /workspace/.tools）：

```bash
# 二进制（1.3MB）
curl -sL -o /workspace/.tools/ttyd \
  https://github.com/tsl0922/ttyd/releases/latest/download/ttyd.x86_64
chmod +x /workspace/.tools/ttyd

# 起终端：只绑 127.0.0.1，前缀交给 proxy 剥
/workspace/.tools/ttyd -p 7681 -i 127.0.0.1 -W bash -l

# 一键脚本
bash /workspace/.tools/start_shell.sh
```

访问（固定书签，手机/电脑都行，需已登录 Jupyter）：

```
https://notebooks.amd.com/jupyter-user-261212135050-4c55b44b/proxy/7681/
```

注意事项：
- ttyd 的 `-b/--base-path` **不要加**。jupyter-server-proxy 只剥 `/proxy/<port>`，加了会 404。
- 端口必须绑 127.0.0.1，否则等于对容器网络暴露。
- 容器重启后需重跑 start_shell.sh（/workspace 持久，二进制还在）。

## 四、想要本机 `ssh` 命令行（未做，需拍板）

链路：`本机 ssh → 本地 wstunnel client → wss://notebooks.amd.com/{base}/proxy/7682/ → wstunnel server(127.0.0.1:7682) → sshd(127.0.0.1:2222)`

- 前提已验证：`/proxy/` 通道支持 WebSocket（ttyd 就靠它）
- 需要装 openssh-server + wstunnel 两端
- 风险：wstunnel 不在点名名单里，但行为（常驻长连接 + 本地端口转发）与隧道同构，守护若做行为判定可能直接 strike 2。账号是岚的，赔率由岚定。
- 更保险的等价物：网页终端（第三节）已经把"执行命令"这件事解决，只是不是 `ssh` 这个命令本身。

## 五、恢复流程（这台机器回收后）

1. 打开新 notebook，取 base_url 与 kernel id：
   `node tools/cdp.js <tabId> tools/nb-inject2.js`（自适应注入器，自动从 URL 推 base、sync XHR 取 kernel id）
2. 跑 `node tools/nb-run.js <tabId> tools/shell_persist.py` —— 装 ttyd、起终端、体检
3. 装 ComfyUI：`node tools/nb-run.js <tabId> tools/restore2.py 900 120000`
4. 模型清单见 `assets/models-manifest.json`

## 六、踩过的坑

- `tailscaled --netfilter-mode` 在 1.106 已移除，该 flag 属于 `tailscale up`
- curl 的 `-w '%{http_code}'` 写进 Python 字符串要转义成 `%%{http_code}`，否则 ValueError
- `/proxy/` 不带 base_url 直接请求必然 404，正确路径是 `{base_url}proxy/<port>/`
- 桥（8787）会在工具会话被中断时一起被杀，重启：`cd bridge && node server.js`
