// node pxgrab.js <tabId> <uid> [count]
// 拉作者作品列表 → 逐个下载 p0 原图 → 解析 NAI PNG 元数据 → 汇总
const fs = require('fs');
const path = require('path');

const API = 'http://127.0.0.1:8787';
const [, , tabIdArg, uid, countArg] = process.argv;
const tabId = Number(tabIdArg);
const count = Number(countArg || 4);

async function ev(expression, timeout = 90000) {
  const r = await fetch(API + '/eval', {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ tabId, expression, timeout })
  });
  const j = await r.json();
  if (!j.ok) throw new Error(j.error);
  return j.result.value;
}

async function dl(url, name) {
  const r = await fetch(API + '/download', {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ tabId, url, name })
  });
  const j = await r.json();
  if (!j.ok) throw new Error(j.error);
  return j.result;
}

function meta(file) {
  const buf = fs.readFileSync(file);
  let p = 8;
  const chunks = [];
  while (p + 8 <= buf.length) {
    const len = buf.readUInt32BE(p);
    const type = buf.toString('ascii', p + 4, p + 8);
    if (type === 'tEXt' || type === 'iTXt') chunks.push(buf.subarray(p + 8, p + 8 + len).toString('latin1'));
    p += 12 + len;
    if (type === 'IEND') break;
  }
  const pick = (k) => {
    const c = chunks.find((x) => x.startsWith(k));
    return c ? c.slice(k.length).replace(/^\0+/, '') : null;
  };
  let js = null;
  try { js = JSON.parse(pick('Comment')); } catch (e) {}
  return { source: pick('Source'), software: pick('Software'), json: js, bytes: buf.length };
}

(async () => {
  const list = await ev(`(async () => {
    const r = await fetch('/ajax/user/${uid}/profile/all?lang=zh', { credentials: 'include' });
    const j = await r.json();
    const ids = Object.keys((j.body && j.body.illusts) || {});
    const out = [];
    for (const id of ids.slice(0, ${count})) {
      const rr = await fetch('/ajax/illust/' + id + '?lang=zh', { credentials: 'include' });
      const jj = await rr.json();
      const b = jj.body || {};
      out.push({ id, title: b.title, w: b.width, h: b.height, url: b.urls && b.urls.original });
    }
    return JSON.stringify(out);
  })()`);

  const items = JSON.parse(list);
  const rows = [];
  for (const it of items) {
    if (!it.url) { rows.push({ ...it, err: 'no url' }); continue; }
    const name = 'px_' + it.id + path.extname(it.url);
    const lp = path.join('C:/Users/minec/Desktop/lan-browser-bridge/shots', name);
    if (fs.existsSync(lp) && fs.statSync(lp).size > 200000) { rows.push({ id: it.id, title: it.title, skip: true }); continue; }
    let d;
    try { d = await dl(it.url, name); } catch (e) { rows.push({ ...it, err: e.message }); continue; }
    let m = null;
    if (/\.png$/i.test(name)) { try { m = meta(path.join('C:/Users/minec/Desktop/lan-browser-bridge/shots', name)); } catch (e) {} }
    rows.push({
      id: it.id, title: it.title, size: it.w + 'x' + it.h, bytes: d.bytes,
      source: m && m.source, software: m && m.software,
      steps: m && m.json && m.json.steps, scale: m && m.json && m.json.scale,
      seed: m && m.json && m.json.seed, noise: m && m.json && m.json.noise_schedule,
      promptHead: m && m.json && String(m.json.prompt).replace(/\s+/g, ' ').slice(0, 300)
    });
  }
  console.log(JSON.stringify(rows, null, 1));
})().catch((e) => { console.log('ERR ' + e.message); process.exit(1); });
