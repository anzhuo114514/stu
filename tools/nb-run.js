// node nb-run.js <tabId> <pyfile> [maxSeconds] [timeoutMs]
// 异步模式：启动 exec 立即返回，之后轮询 window.__res，不会堵死 CDP 队列
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const [, , tabId, pyfile, maxSeconds = '600', tmo = '120000'] = process.argv;
if (!tabId || !pyfile) {
  console.error('usage: node nb-run.js <tabId> <pyfile> [maxSeconds] [timeoutMs]');
  process.exit(1);
}

const code = fs.readFileSync(pyfile, 'utf8');
const tmp = path.join(__dirname, '_tmp-nbrun.js');

const run = (expr) => {
  fs.writeFileSync(tmp, expr);
  return execFileSync(process.execPath, [path.join(__dirname, 'cdp.js'), tabId, tmp, 'x', tmo], {
    maxBuffer: 1 << 28,
    encoding: 'utf8'
  }).trim();
};

const start = run(`(() => {
  window.__res = null;
  window.__err = null;
  window.__t0 = Date.now();
  if (!window.__nb) { window.__err = "injector missing"; return "no-injector"; }
  window.__nb.exec(${JSON.stringify(code)}, ${Number(maxSeconds) * 1000})
    .then((r) => { window.__res = r; })
    .catch((e) => { window.__err = String((e && e.message) || e); });
  return "started";
})()`);

if (start !== 'started') {
  console.error('start failed:', start);
  process.exit(2);
}

(async () => {
  const deadline = Date.now() + Number(maxSeconds) * 1000 + 30000;
  for (;;) {
    const out = run(
      `JSON.stringify({ r: window.__res, e: window.__err, ms: window.__res ? 0 : Date.now() - (window.__t0 || 0) })`
    );
    let j;
    try {
      j = JSON.parse(out);
    } catch {
      console.error('poll parse:', out.slice(0, 120));
      process.exit(3);
    }
    if (j.r !== null && j.r !== undefined) {
      process.stdout.write(j.r);
      process.exit(0);
    }
    if (j.e) {
      console.error('ERR', j.e);
      process.exit(4);
    }
    if (Date.now() > deadline) {
      console.error('TIMEOUT waiting kernel');
      process.exit(5);
    }
    await new Promise((r) => setTimeout(r, 1500));
  }
})();
