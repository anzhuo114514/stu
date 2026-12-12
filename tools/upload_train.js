// node upload_train.js <tabId>
// 上传训练素材到 Jupyter /workspace/train_imgs/，caption 打包成一个 json
const fs = require('fs');
const path = require('path');

const API = 'http://127.0.0.1:8787';
const tabId = Number(process.argv[2]);
const DIR = 'C:/Users/minec/Desktop/lan-browser-bridge/.tmp/train_final';

async function ev(expression, timeout = 180000) {
  const r = await fetch(API + '/eval', {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ tabId, expression, timeout })
  });
  const j = await r.json();
  if (!j.ok) throw new Error(j.error);
  return j.result.value;
}

async function put(remote, b64) {
  const expr = `(async () => {
    const m = location.pathname.match(/^(\\/jupyter-[^\\/]+\\/)/);
    const base = m ? m[1] : '/';
    const ck = document.cookie.match(/_xsrf=([^;]+)/);
    const tok = ck ? decodeURIComponent(ck[1]) : null;
    const r = await fetch(base + 'api/contents/${remote}', {
      method: 'PUT',
      headers: Object.assign({ 'content-type': 'application/json' }, tok ? { 'X-XSRFToken': tok } : {}),
      body: JSON.stringify({ type: 'file', format: 'base64', content: '${b64}' })
    });
    return r.status;
  })()`;
  return ev(expr);
}

(async () => {
  // 建目录
  try {
    await ev(`(async () => {
      const m = location.pathname.match(/^(\\/jupyter-[^\\/]+\\/)/);
      const base = m ? m[1] : '/';
      const ck = document.cookie.match(/_xsrf=([^;]+)/);
      const tok = ck ? decodeURIComponent(ck[1]) : null;
      const r = await fetch(base + 'api/contents/train_imgs', {
        method: 'PUT',
        headers: Object.assign({ 'content-type': 'application/json' }, tok ? { 'X-XSRFToken': tok } : {}),
        body: JSON.stringify({ type: 'directory' })
      });
      return r.status;
    })()`);
  } catch (e) {}

  const files = fs.readdirSync(DIR).filter((f) => f.endsWith('.jpg'));
  let ok = 0;
  for (const f of files) {
    const b64 = fs.readFileSync(path.join(DIR, f)).toString('base64');
    try {
      const st = await put('train_imgs/' + f, b64);
      if (st === 201) { ok++; process.stdout.write('.'); }
      else console.log('\nFAIL ' + f + ' status ' + st);
    } catch (e) {
      console.log('\nERR ' + f + ' ' + e.message.slice(0, 60));
    }
  }

  // caption 打包
  const caps = {};
  for (const f of fs.readdirSync(DIR).filter((x) => x.endsWith('.txt'))) {
    caps[f.replace(/\.txt$/, '')] = fs.readFileSync(path.join(DIR, f), 'utf8').trim();
  }
  const capB64 = Buffer.from(JSON.stringify(caps, null, 1)).toString('base64');
  const st2 = await put('train_imgs/captions.json', capB64);
  console.log(`\nimgs ok=${ok}/${files.length} captions=${Object.keys(caps).length} status=${st2}`);
})();
