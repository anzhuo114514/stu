// node grab_book.js <tabId> <illustId> <datePath> <pages> <prefix>
// 批量下载某本作品的所有页
const fs = require('fs');
const path = require('path');

const API = 'http://127.0.0.1:8787';
const [, , tabIdArg, illustId, datePath, pagesArg, prefix] = process.argv;
const tabId = Number(tabIdArg);
const pages = Number(pagesArg);
const OUT = 'C:/Users/minec/Desktop/lan-browser-bridge/.tmp/train_raw';

fs.mkdirSync(OUT, { recursive: true });

(async () => {
  let ok = 0, fail = 0;
  for (let i = 0; i < pages; i++) {
    const url = `https://i.pximg.net/img-original/img/${datePath}/${illustId}_p${i}.png`;
    const name = `${prefix}_p${String(i).padStart(2, '0')}.png`;
    const local = path.join(OUT, name);
    if (fs.existsSync(local) && fs.statSync(local).size > 50000) { ok++; continue; }
    try {
      const r = await fetch(API + '/download', {
        method: 'POST',
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ tabId, url, name })
      });
      const j = await r.json();
      if (!j.ok) { fail++; console.log('FAIL p' + i + ' ' + j.error.slice(0, 80)); continue; }
      // 桥把文件存到 shots/，搬到训练目录
      const src = j.result.path;
      fs.copyFileSync(src, local);
      fs.unlinkSync(src);
      ok++;
      process.stdout.write('.');
    } catch (e) {
      fail++;
      console.log('ERR p' + i + ' ' + e.message.slice(0, 60));
    }
  }
  console.log(`\n${prefix}: ok=${ok} fail=${fail} dir=${OUT}`);
})();
