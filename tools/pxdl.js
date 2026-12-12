// node pxdl.js <tabId> <imageUrl> <outFile>
// 通过 CDP 在浏览器里下载图片（绕过本地代理），再解析 PNG tEXt 元数据
const fs = require('fs');

const API = 'http://127.0.0.1:8787';
const [, , tabIdArg, url, outFile] = process.argv;
const tabId = Number(tabIdArg);

async function cdp(method, params) {
  const r = await fetch(API + '/cdp', {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ tabId, method, params })
  });
  const j = await r.json();
  if (!j.ok) throw new Error(j.error);
  return j.result.result;
}

function readPngText(buf) {
  const out = [];
  let p = 8;
  while (p + 8 <= buf.length) {
    const len = buf.readUInt32BE(p);
    const type = buf.toString('ascii', p + 4, p + 8);
    if (type === 'tEXt' || type === 'iTXt' || type === 'zTXt') {
      const data = buf.subarray(p + 8, p + 8 + len);
      out.push({ type, text: data.toString('latin1').slice(0, 6000) });
    }
    p += 12 + len;
    if (type === 'IEND') break;
  }
  return out;
}

(async () => {
  const ft = await cdp('Page.getFrameTree', {});
  const frameId = (ft && ft.frameTree && ft.frameTree.frame && ft.frameTree.frame.id) || ft.frame.id;
  await cdp('Network.enable', {});

  let res;
  try {
    res = await cdp('Network.loadNetworkResource', {
      url,
      options: { disableCache: false, includeCredentials: true },
      frameId
    });
  } catch (e) {
    console.log('loadNetworkResource FAILED: ' + e.message);
    process.exit(2);
  }

  const stream = res && res.stream;
  if (!stream) {
    console.log('no stream: ' + JSON.stringify(res).slice(0, 300));
    process.exit(3);
  }

  const chunks = [];
  let off = 0;
  for (let i = 0; i < 400; i++) {
    const r = await cdp('IO.read', { handle: stream, offset: off, size: 1 << 20 });
    if (r && r.data) {
      const b = Buffer.from(r.data, 'base64');
      chunks.push(b);
      off += b.length;
    }
    if (!r || r.eof) break;
  }
  try { await cdp('IO.close', { handle: stream }); } catch (e) {}

  const buf = Buffer.concat(chunks);
  if (outFile) fs.writeFileSync(outFile, buf);

  const texts = readPngText(buf);
  console.log(JSON.stringify({
    bytes: buf.length,
    httpStatus: res.resource && res.resource.httpStatusCode,
    chunks: texts.map((t) => ({ type: t.type, len: t.text.length, head: t.text.slice(0, 40) }))
  }, null, 1));

  for (const t of texts) {
    if (/Comment|parameters|prompt/i.test(t.text.slice(0, 20))) {
      fs.writeFileSync(outFile + '.meta.txt', t.text);
      console.log('--- META ---');
      console.log(t.text.slice(0, 4000));
    }
  }
})().catch((e) => {
  console.log('ERR ' + e.message);
  process.exit(1);
});
