// node px_harvest.js <tabId> <id1,id2,...>
// 浏览器打开作品页抓原图 URL → 本机 curl 下载（带 Referer）→ 解析 NAI 元数据
const fs = require('fs');
const path = require('path');
const { execFile } = require('child_process');
const { promisify } = require('util');
const execFileAsync = promisify(execFile);
const { baseUrl } = require('./_bridge');

const [, , tabIdArg, idList] = process.argv;
const tabId = Number(tabIdArg);
const ids = idList.split(',').map((s) => s.trim()).filter(Boolean);
const OUT = path.resolve(__dirname, '..', '..', '.px-raw');
fs.mkdirSync(OUT, { recursive: true });

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function api(pathname, body) {
  const base = await baseUrl();
  const r = await fetch(base + pathname, {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify(body)
  });
  return r.json();
}

async function grabOrig(id) {
  await api('/navigate', { tabId, url: `https://www.pixiv.net/artworks/${id}`, wait: 4000 });
  await sleep(1200);
  const js = `(() => {
    const h = document.documentElement.innerHTML;
    const m = h.match(/https:\\/\\/i\\.pximg\\.net\\/img-original\\/[^"\\\\]+/);
    const ai = (h.match(/"aiType":(\\d+)/) || [])[1];
    return JSON.stringify({ orig: m ? m[0] : null, ai: ai || null });
  })()`;
  const tmp = path.join(__dirname, '_tmp_px.js');
  fs.writeFileSync(tmp, js);
  const base = await baseUrl();
  const r = await fetch(base + '/eval', {
    method: 'POST', headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ tabId, expression: js, timeout: 25000 })
  });
  const j = await r.json();
  if (!j.ok) return { id, err: j.error };
  try { return Object.assign({ id }, JSON.parse(j.result.value)); }
  catch { return { id, err: 'parse: ' + String(j.result.value).slice(0, 80) }; }
}

function parsePNG(buf) {
  const out = { chunks: [], meta: {} };
  let p = 8;
  while (p + 8 <= buf.length) {
    const len = buf.readUInt32BE(p);
    const type = buf.toString('latin1', p + 4, p + 8);
    if (type === 'tEXt' || type === 'iTXt' || type === 'zTXt') {
      const raw = buf.subarray(p + 8, p + 8 + len);
      out.chunks.push(type);
      if (type === 'tEXt') {
        const zi = raw.indexOf(0);
        const k = raw.subarray(0, zi).toString('latin1');
        out.meta[k] = raw.subarray(zi + 1).toString('utf8');
      }
    }
    p += 12 + len;
    if (type === 'IEND') break;
  }
  return out;
}

(async () => {
  const report = [];
  for (const id of ids) {
    const g = await grabOrig(id);
    if (!g.orig) { report.push({ id, status: 'no-url', ai: g.ai }); continue; }

    const file = path.join(OUT, `px_${id}.png`);
    try {
      await execFileAsync('curl.exe', [
        '-sL', '--max-time', '90',
        '-x', 'socks5h://127.0.0.1:10808',
        '-H', 'Referer: https://www.pixiv.net/',
        '-H', 'User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
        '-o', file, g.orig
      ], { maxBuffer: 1 << 26 });
    } catch (e) {
      report.push({ id, status: 'curl-fail', err: String(e.message).slice(0, 60) });
      continue;
    }
    if (!fs.existsSync(file)) { report.push({ id, status: 'no-file' }); continue; }

    const buf = fs.readFileSync(file);
    const magic = buf.subarray(0, 4).toString('hex');
    if (magic !== '89504e47') {
      report.push({ id, status: 'not-png', magic, bytes: buf.length });
      fs.unlinkSync(file);
      continue;
    }

    const { chunks, meta } = parsePNG(buf);
    let cm = null;
    try { cm = JSON.parse(meta.Comment || 'null'); } catch { }

    const rec = {
      id,
      kb: Math.round(buf.length / 1024),
      source: meta.Source || null,
      ai: g.ai,
      steps: cm && cm.steps, scale: cm && cm.scale,
      seed: cm && cm.seed, size: cm ? `${cm.width}x${cm.height}` : null,
      sampler: cm && cm.sampler, noise: cm && cm.noise_schedule,
      promptLen: cm && cm.prompt ? cm.prompt.length : 0,
      artistBlock: null,
      status: cm ? 'HAS-META' : 'no-meta'
    };

    if (cm && cm.prompt) {
      const m = cm.prompt.match(/<artist>[\s\S]*?<\/artist>/i);
      if (m) rec.artistBlock = m[0].slice(0, 400);
      rec.prompt = cm.prompt;
      rec.uc = cm.uc;
      fs.writeFileSync(path.join(OUT, `meta_${id}.json`), JSON.stringify(cm, null, 1));
    } else {
      fs.unlinkSync(file);
    }
    report.push(rec);
  }

  fs.writeFileSync(path.join(OUT, 'harvest-report.json'), JSON.stringify(report, null, 1));
  for (const r of report) {
    console.log(`[${r.id}] ${r.status}  ${r.source || ''}  ${r.size || ''}  ${r.steps || ''}步 scale=${r.scale || ''} ${r.artistBlock ? 'ARTISTS✓' : ''}`);
  }
  const withMeta = report.filter((r) => r.status === 'HAS-META').length;
  console.log(`\n有元数据 ${withMeta} / ${ids.length}`);
})();
