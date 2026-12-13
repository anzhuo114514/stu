// 不阻塞版注入器：网络请求 fire-and-forget，结果写 window.__nbState，
// 立刻返回，不会把页面的 evaluate 队列卡死。
// 用法：注入后轮询 window.__nbReady；就绪后再用 nb-run.js。
(async () => {
  if (window.__nb && window.__nb.exec) return 'already:' + window.__nb.kid;

  const base = location.pathname.match(/^\/jupyter-user-[^\/]+\//)?.[0]
    || (location.pathname === '/' ? null : null);
  if (!base) return 'not-a-pod-page:' + location.pathname;

  const tokMatch = location.search.match(/[?&]token=([^&]+)/);
  const tok = tokMatch ? tokMatch[1] : null;
  const q = (p) => tok ? p + (p.includes('?') ? '&' : '?') + 'token=' + tok : p;

  window.__nbState = { stage: 'init', err: null, kid: null, base, token: tok };
  window.__nbReady = false;

  const J = async (path, opts) => {
    const r = await fetch(q(base + path), Object.assign({ signal: AbortSignal.timeout(10000) }, opts || {}));
    const text = await r.text();
    return { status: r.status, text };
  };

  (async () => {
    let ker = null;
    try {
      window.__nbState.stage = 'list-kernels';
      const l = await J('api/kernels');
      if (l.status === 200) {
        const ks = JSON.parse(l.text);
        ker = ks.find((k) => k.name && k.name.includes('python')) || ks[0] || null;
        window.__nbState.listStatus = l.status;
        window.__nbState.found = ks.length;
      } else {
        window.__nbState.listStatus = l.status;
        window.__nbState.listBody = l.text.slice(0, 200);
      }
    } catch (e) {
      window.__nbState.err = 'list: ' + (e && e.message);
      window.__nbState.stage = 'fail';
      return;
    }

    if (!ker) {
      try {
        window.__nbState.stage = 'create-kernel';
        const c = await J('api/kernels', {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ name: 'python3' })
        });
        window.__nbState.createStatus = c.status;
        if (c.status !== 201) {
          window.__nbState.err = 'create ' + c.status + ' ' + c.text.slice(0, 150);
          window.__nbState.stage = 'fail';
          return;
        }
        ker = JSON.parse(c.text);
      } catch (e) {
        window.__nbState.err = 'create: ' + (e && e.message);
        window.__nbState.stage = 'fail';
        return;
      }
    }

    const kid = ker.id;
    window.__nbState.kid = kid;
    window.__nbState.stage = 'ws';
    const wsProto = location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${wsProto}//${location.host}${q(base + 'api/kernels/' + kid + '/channels')}`;

    let ws, seq = 0;
    const pending = new Map();

    const boot = () => new Promise((resolve, reject) => {
      ws = new WebSocket(wsUrl);
      const to = setTimeout(() => reject(new Error('ws timeout')), 12000);
      ws.onopen = () => { clearTimeout(to); resolve(); };
      ws.onerror = () => { clearTimeout(to); reject(new Error('ws error')); };
      ws.onmessage = (ev) => {
        let m; try { m = JSON.parse(ev.data); } catch { return; }
        const pid = m.parent_header && m.parent_header.msg_id;
        if (!pid || !pending.has(pid)) return;
        const p = pending.get(pid);
        if (m.msg_type === 'stream') p.out.push(m.content.text);
        else if (m.msg_type === 'execute_result' || m.msg_type === 'display_data') {
          if (m.content.data && m.content.data['text/plain']) p.out.push(m.content.data['text/plain']);
        } else if (m.msg_type === 'error') {
          p.out.push('ERR ' + (m.content.ename || '') + ': ' + (m.content.evalue || ''));
        } else if (m.msg_type === 'execute_reply') {
          pending.delete(pid); p.resolve(p.out.join(''));
        }
      };
    });

    try {
      await boot();
      window.__nbReady = true;
      window.__nbState.stage = 'ready';
    } catch (e) {
      window.__nbState.err = 'ws: ' + (e && e.message);
      window.__nbState.stage = 'fail';
      return;
    }

    window.__nb = {
      kid, base, token: tok,
      exec(code, timeoutMs = 120000) {
        return new Promise((resolve, reject) => {
          if (!window.__nbReady) { reject(new Error('not ready')); return; }
          const id = 'm' + (++seq);
          pending.set(id, { resolve, reject, out: [] });
          ws.send(JSON.stringify({
            header: { msg_id: id, username: 'x', session: kid, msg_type: 'execute_request', version: '5.3', date: new Date().toISOString() },
            parent_header: {}, metadata: {},
            content: { code, silent: false, store_history: false, user_expressions: {}, allow_stdin: false, stop_on_error: false },
            channel: 'shell'
          }));
          setTimeout(() => { if (pending.has(id)) { pending.delete(id); reject(new Error('exec timeout')); } }, timeoutMs);
        });
      }
    };
  })();

  return 'started base=' + base + ' token=' + (tok ? 'yes' : 'no');
})()
