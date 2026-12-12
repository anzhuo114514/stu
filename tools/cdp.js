// node cdp.js <tabId> <script.js> [arg] [timeoutMs]
// 若脚本里出现 __ARG__，会被替换为第三个参数的 JSON 字符串
const fs = require('fs');

const [, , tabId, file, arg, timeoutMs] = process.argv;
if (!tabId || !file) {
  console.error('usage: node cdp.js <tabId> <script.js> [arg] [timeoutMs]');
  process.exit(1);
}

let expression = fs.readFileSync(file, 'utf8');
if (arg !== undefined) {
  expression = expression.split('__ARG__').join(JSON.stringify(arg));
}

fetch('http://127.0.0.1:8787/eval', {
  method: 'POST',
  headers: { 'content-type': 'application/json' },
  body: JSON.stringify({ tabId: Number(tabId), expression, timeout: timeoutMs ? Number(timeoutMs) : undefined })
})
  .then((r) => r.json())
  .then((j) => {
    if (!j.ok) {
      console.error('ERR', j.error);
      process.exit(2);
    }
    const v = j.result.value;
    console.log(typeof v === 'string' ? v : JSON.stringify(v, null, 2));
  })
  .catch((e) => {
    console.error('REQUEST FAILED', e.message);
    process.exit(3);
  });
