// node upload_file.js <tabId> <localFile> <remotePath>
// 单文件分块上传（base64 切片写远端），适用于 .safetensors 等二进制
const fs = require('fs');
const path = require('path');

const [, , tabIdArg, localFile, remotePath] = process.argv;
if (!tabIdArg || !localFile || !remotePath) {
  console.error('usage: node upload_file.js <tabId> <localFile> <remotePath>');
  process.exit(1);
}
const tabId = Number(tabIdArg);
const CHUNK = 60000;   // 更小的块，避免单次 exec 超时

async function run(code, timeout = 120000) {
  const { baseUrl } = require('./_bridge');
  const base = await baseUrl();
  const r = await fetch(base + '/eval', {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify({
      tabId,
      expression: `window.__nb.exec(${JSON.stringify(code)}, ${timeout})`,
      timeout: timeout + 25000
    })
  });
  const j = await r.json();
  if (!j.ok) throw new Error(j.error);
  return j.result.value;
}

(async () => {
  const buf = fs.readFileSync(localFile);
  const total = buf.length;
  const b64 = buf.toString('base64');
  console.log(`本地 ${path.basename(localFile)} ${(total / 1048576).toFixed(1)}MB -> ${remotePath}`);

  const dir = remotePath.replace(/\/[^/]+$/, '');
  const mk = `import os, json\nos.makedirs(${JSON.stringify(dir)}, exist_ok=True)\nopen(${JSON.stringify(remotePath)},"wb").close()\nprint(json.dumps({"ok": True}))`;
  await run(mk, 120000);

  const n = Math.ceil(b64.length / CHUNK);
  const t0 = Date.now();
  for (let i = 0; i < n; i++) {
    const piece = b64.slice(i * CHUNK, (i + 1) * CHUNK);
    const code =
      `import base64\n` +
      `open(${JSON.stringify(remotePath)},"ab").write(base64.b64decode(${JSON.stringify(piece)}))\n` +
      `print("ok")`;
    for (let attempt = 0; attempt < 4; attempt++) {
      try { await run(code, 150000); break; }
      catch (e) {
        if (attempt === 3) throw e;
        await new Promise((r) => setTimeout(r, 1200));
      }
    }
    if (i % 25 === 0) process.stdout.write(`\r${i + 1}/${n} (${((i + 1) / n * 100).toFixed(0)}%)   `);
  }

  const size = await run(`import os;print(os.path.getsize(${JSON.stringify(remotePath)}))`);
  const ok = Number(size) === total;
  console.log(`\n远端大小 ${size} / 期望 ${total}  ${ok ? 'OK' : 'MISMATCH'}  用时 ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  if (!ok) process.exit(2);
})();
