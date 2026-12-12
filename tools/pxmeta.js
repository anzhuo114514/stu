// node pxmeta.js <png...>  —— 提取 NAI PNG 的 Comment/参数并汇总
const fs = require('fs');

function chunks(buf) {
  const out = [];
  let p = 8;
  while (p + 8 <= buf.length) {
    const len = buf.readUInt32BE(p);
    const type = buf.toString('ascii', p + 4, p + 8);
    if (type === 'tEXt' || type === 'iTXt' || type === 'zTXt') {
      out.push({ type, raw: buf.subarray(p + 8, p + 8 + len).toString('latin1') });
    }
    p += 12 + len;
    if (type === 'IEND') break;
  }
  return out;
}

const files = process.argv.slice(2);
for (const f of files) {
  let buf;
  try { buf = fs.readFileSync(f); } catch (e) { console.log(f, 'READ ERR'); continue; }
  const cs = chunks(buf);
  const get = (k) => {
    const c = cs.find((x) => x.raw.startsWith(k));
    return c ? c.raw.slice(k.length).replace(/^\0+/, '') : null;
  };
  const comment = get('Comment');
  let meta = null;
  try { meta = JSON.parse(comment); } catch (e) {}

  console.log('===== ' + f.split(/[\\/]/).pop() + '  (' + Math.round(buf.length / 1024) + ' KB)');
  console.log('  Software : ' + (get('Software') || '-'));
  console.log('  Source   : ' + (get('Source') || '-'));
  if (!meta) { console.log('  (no Comment json)'); continue; }
  const p = meta.prompt || '';
  // 画师串：artist 标签、带权重标签、以及前 200 字
  const tags = p.split(/[,\n]/).map((s) => s.trim()).filter(Boolean);
  const artists = tags.filter((t) => /artist|feipin|sincos|::/i.test(t) && t.length < 60);
  console.log('  steps    : ' + meta.steps + '  scale ' + meta.scale + '  ' + meta.noise_schedule + '  seed ' + meta.seed);
  console.log('  size     : ' + meta.width + 'x' + meta.height);
  console.log('  weights  : ' + JSON.stringify(artists.slice(0, 12)));
  console.log('  prompt   : ' + p.replace(/\s+/g, ' ').slice(0, 260) + ' …');
  if (meta.uc) console.log('  uc       : ' + String(meta.uc).replace(/\s+/g, ' ').slice(0, 200));
}
