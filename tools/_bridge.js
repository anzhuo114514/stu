// 桥端口解析：8787 常被别的进程抢占，这里自动找出真正在跑桥的端口。
// 优先级：环境变量 LAN_BRIDGE_PORT > 8787..8790 依次探测。
const PORTS = [8787, 8788, 8789, 8790];

let cached = null;

async function baseUrl() {
  if (process.env.LAN_BRIDGE_PORT) return `http://127.0.0.1:${process.env.LAN_BRIDGE_PORT}`;
  if (cached) return cached;
  for (const p of PORTS) {
    try {
      const r = await fetch(`http://127.0.0.1:${p}/health`, { signal: AbortSignal.timeout(1200) });
      if (!r.ok) continue;
      const j = await r.json();
      // 必须是桥，不能是别的服务
      if (j && j.ok === true && j.result && typeof j.result.port === 'number') {
        cached = `http://127.0.0.1:${j.result.port}`;
        return cached;
      }
    } catch { /* 继续试下一个 */ }
  }
  throw new Error('没有找到正在运行的桥（试过 ' + PORTS.join('/') + '）');
}

module.exports = { baseUrl, PORTS };
