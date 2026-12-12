// node grab_set.js <tabId> <listJson> <outDir> <prefix>
const fs = require('fs');
const path = require('path');

const API = 'http://127.0.0.1:8787';
const [, , tabIdArg, listFile, outDir, prefix] = process.argv;
const tabId = Number(tabIdArg);
fs.mkdirSync(outDir, { recursive: true });

const items = JSON.parse(fs.readFileSync(listFile, 'utf8'));

(async () => {
  let ok = 0, fail = 0;
  for (let i = 0; i < items.length; i++) {
    const it = items[i];
    if (!it.url) { fail++; continue; }
    const ext = path.extname(it.url) || '.png';
    const name = `${prefix}_${String(i).padStart(2, '0')}_${it.id}${ext}`;
    const local = path.join(outDir, name);
    if (fs.existsSync(local) && fs.statSync(local).size > 40000) { ok++; continue; }
    try {
      const r = await fetch(API + '/download', {
        method: 'POST',
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ tabId, url: it.url, name })
      });
      const j = await r.json();
      if (!j.ok) { fail++; continue; }
      fs.copyFileSync(j.result.path, local);
      fs.unlinkSync(j.result.path);
      ok++;
      process.stdout.write('.');
    } catch (e) {
      fail++;
    }
  }
  console.log(`\n${prefix}: ok=${ok} fail=${fail}`);
})();
