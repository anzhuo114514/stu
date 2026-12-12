// node llm.js <promptFile> [maxTokens]
// 调 xingchiapi 的 Responses API（伪装 codex 客户端），把纯文本打到 stdout
const fs = require('fs');

const KEY = 'sk-ca60ec9808877a621328b11160a588e953afa5efc89378a7efabab653ae6b376';
const URL = 'https://api.xingchiapi.com/v1/responses';
const MODEL = 'gpt-6.1-sol';

const file = process.argv[2];
const maxOut = Number(process.argv[3] || 2400);
if (!file) {
  console.error('usage: node llm.js <promptFile> [maxTokens]');
  process.exit(1);
}

const input = fs.readFileSync(file, 'utf8');

(async () => {
  const t0 = Date.now();
  const r = await fetch(URL, {
    method: 'POST',
    headers: {
      authorization: 'Bearer ' + KEY,
      'content-type': 'application/json',
      'user-agent': 'codex_cli_rs/0.20.0',
      originator: 'codex_cli_rs'
    },
    body: JSON.stringify({ model: MODEL, input, max_output_tokens: maxOut })
  });
  const j = await r.json();
  if (j.error) {
    console.error('API ERROR: ' + JSON.stringify(j.error));
    process.exit(2);
  }

  const texts = [];
  for (const o of j.output || []) {
    if (o.type === 'message' && Array.isArray(o.content)) {
      for (const c of o.content) {
        if (c.type === 'output_text' && c.text) texts.push(c.text);
      }
    }
  }
  const usage = j.usage || {};
  console.error('[llm] ' + ((Date.now() - t0) / 1000).toFixed(1) + 's  in=' + (usage.input_tokens || '?') +
    ' out=' + (usage.output_tokens || '?') + ' status=' + j.status);
  process.stdout.write(texts.join('\n'));
  if (!texts.length) console.error('[llm] no output_text, keys=' + Object.keys(j).join(','));
})();
