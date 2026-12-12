window.__nb = (() => {
  // 自适应：base 从当前 URL 推断，kernel id 用同步 XHR 现取
  const m = location.pathname.match(/^(\/jupyter-[^\/]+\/)/);
  const base = m ? m[1] : '/';
  let kid = null, kerr = null;
  try {
    const x = new XMLHttpRequest();
    x.open('GET', base + 'api/kernels', false); // sync
    x.send();
    const ks = JSON.parse(x.responseText || '[]');
    if (ks.length) {
      const pref = ks.find((k) => k.name && /python/i.test(k.name)) || ks[0];
      kid = pref.id;
    } else kerr = 'no kernels';
  } catch (e) { kerr = String(e); }

  const url = (location.protocol === 'https:' ? 'wss://' : 'ws://') + location.host + base +
    'api/kernels/' + kid + '/channels';

  let ws = null, ready = null, seq = 0;
  const waiters = new Map();

  function connect() {
    if (ready) return ready;
    ready = new Promise((resolve, reject) => {
      ws = new WebSocket(url); // v0 子协议
      const t = setTimeout(() => reject(new Error('ws open timeout')), 15000);
      ws.onopen = () => { clearTimeout(t); resolve(); };
      ws.onerror = () => reject(new Error('ws error'));
      ws.onclose = () => { ready = null; ws = null; };
      ws.onmessage = (ev) => {
        let msg; try { msg = JSON.parse(ev.data); } catch { return; }
        const pid = msg.parent_header && msg.parent_header.msg_id;
        const w = pid && waiters.get(pid);
        if (!w) return;
        if (msg.msg_type === 'stream') w.out.push(msg.content.text);
        else if (msg.msg_type === 'execute_result' || msg.msg_type === 'display_data') {
          const d = msg.content.data || {};
          if (d['text/plain'] !== undefined) w.out.push(d['text/plain']);
        } else if (msg.msg_type === 'error') {
          w.out.push('ERROR ' + msg.content.ename + ': ' + msg.content.evalue + '\n' + (msg.content.traceback || []).join('\n'));
        } else if (msg.msg_type === 'execute_reply') w.done();
      };
    });
    return ready;
  }

  async function exec(code, timeout = 180000) {
    await connect();
    const id = 'lan-' + (++seq) + '-' + Date.now();
    const out = [];
    const p = new Promise((resolve, reject) => {
      const t = setTimeout(() => { waiters.delete(id); reject(new Error('kernel timeout ' + timeout + 'ms')); }, timeout);
      waiters.set(id, { out, done: () => { clearTimeout(t); waiters.delete(id); resolve(out.join('')); } });
    });
    ws.send(JSON.stringify({
      header: { msg_id: id, username: 'lan', session: 'lan-session', msg_type: 'execute_request', version: '5.3' },
      parent_header: {}, metadata: {},
      content: { code, silent: false, store_history: false, user_expressions: {}, allow_stdin: false, stop_on_error: true },
      channel: 'shell'
    }));
    return p;
  }

  return { exec, base, kid, kerr, state: () => (ws ? ws.readyState : -1) };
})();
'ok base=' + window.__nb.base + ' kid=' + window.__nb.kid + ' err=' + window.__nb.kerr + ' state=' + window.__nb.state();
