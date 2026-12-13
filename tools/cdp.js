// node cdp.js <tabId> <script.js> [arg] [timeoutMs]
// 若脚本里出现 __ARG__，会被替换为第三个参数的 JSON 字符串
// 桥端口自动探测（见 _bridge.js），可用 LAN_BRIDGE_PORT 覆盖
const fs = require('fs');
const { baseUrl } = require('./_bridge');

const [, , tabId, file, arg, timeoutMs] = process.argv;
if (!tabId || !file) {
  console.error('usage: node cdp.js <tabId> <script.js> [arg] [timeoutMs]');
  process.exit(1);
}

let expression;
if (file === '-') {
  // 从 stdin 读表达式
  expression = fs.readFileSync(0, 'utf8');
} else {
  expression = fs.readFileSync(file, 'utf8');
}
if (arg !== undefined && arg !== 'x') {
  expression = expression.split('__ARG__').join(JSON.stringify(arg));
}

(async () => {
  const base = await baseUrl();
  const r = await fetch(base + '/eval', {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ tabId: Number(tabId), expression, timeout: timeoutMs ? Number(timeoutMs) : undefined })
  });
  const j = await r.json();
  if (!j.ok) {
    console.error('ERR', j.error);
    process.exit(2);
  }
  const v = j.result.value;
  console.log(typeof v === 'string' ? v : JSON.stringify(v, null, 2));
})().catch((e) => {
  console.error('REQUEST FAILED', e.message);
  process.exit(3);
});
