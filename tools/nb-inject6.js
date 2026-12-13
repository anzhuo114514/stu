// 不阻塞版注入器（修正路径版）
// 教训：在 /lab 页面里 fetch('api/xxx') 会命中 JupyterLab 的 SPA 路由，返回 HTML；
// 必须用带 base_url 的绝对路径 '/jupyter-user-xxx/api/xxx'。
(async () => {
  if (window.__nb && window.__nb.exec) return 'already:' + window.__nb.kid;

  const base = location.pathname.match(/^\/jupyter-user-[^\/]+\//)?.[0];
  if (!base) return 'not-a-pod-page:' + location.pathname;

  const tokMatch = location.search.match(/[?&]token=([^&]+)/);
  const tok = tokMatch ? tokMatch[1] : null;
  const q = (p) => tok ? p + (p.includes('?') ? '&' : '?') + 'token=' + tok : p;

  window.__nbState = { stage: 'init', err: null, kid: null, base, token: tok };
  window.__nbReady = false;

  // Jupyter 的 POST 要求 X-XSRFToken，值取自 _xsrf cookie 的第二段
  const xsrf = (() => {
    const m = document.cookie.match(/_xsrf=([^;]+)/);
    if (!m) return null;
    const parts = decodeURIComponent(m[1]).split('|');
    return parts.length >= 2 ? parts[1] : null;
  })();

  const J = async (path, opts) => {
    const o = Object.assign({ signal: AbortSignal.timeout(12000) }, opts || {});
    if (o.method && o.method !== 'GET') {
      o.headers = Object.assign({}, o.headers || {});
      if (xsrf) o.headers['X-XSRFToken'] = xsrf;
      // Jupyter 的 XSRF 校验也接受 POST 参数里的 _xsrf（比 header 更可靠）
      if (xsrf && typeof o.body === 'string') {
        try {
          const j = JSON.parse(o.body || '{}');
          j._xsrf = xsrf;
          o.body = JSON.stringify(j);
        } catch { /* 非 JSON body 就用 header */ }
      }
    }
    const r = await fetch(q(base + path), o);
    const text = await r.text();
    return { status: r.status, text, ct: r.headers.get('content-type') || '' };
  };

  (async () => {
    let ker = null;
    try {
      window.__nbState.stage = 'list-kernels';
      const l = await J('api/kernels');
      window.__nbState.listStatus = l.status;
      window.__nbState.listCt = l.ct;
      if (l.status === 200 && l.ct.includes('json')) {
        const ks = JSON.parse(l.text);
        window.__nbState.found = ks.length;
        ker = ks.find((k) => k.name && k.name.includes('python')) || ks[0] || null;
      } else {
        window.__nbState.listBody = l.text.slice(0, 150);
      }
    } catch (e) {
      window.__nbState.err = 'list: ' + (e && e.message);
      window.__nbState.stage = 'fail';
      return;
    }

    if (!ker) {
      // 先再列一次：JupyterLab 前端打开 notebook 时会自己建内核
      try {
        const l2 = await J('api/kernels');
        if (l2.status === 200 && l2.ct.includes('json')) {
          const ks2 = JSON.parse(l2.text);
          ker = ks2.find((k) => k.name && k.name.includes('python')) || ks2[0] || null;
        }
      } catch { /* ignore */ }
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
          window.__nbState.err = 'create ' + c.status + ' ' + c.text.slice(0, 120);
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

    try {
      await new Promise((resolve, reject) => {
        ws = new WebSocket(wsUrl);
        const to = setTimeout(() => reject(new Error('ws timeout')), 15000);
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

  return 'started base=' + base;
})()
