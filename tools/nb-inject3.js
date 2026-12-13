// 在 pod 下任意页面执行：纯 XHR 直连 Jupyter API 建/复用 kernel，提供 window.__nb.exec(code)
// 不依赖 JupyterLab 前端渲染。用法：在这页注入一次，然后 nb-run.js 即可工作。
(async () => {
  const base = location.pathname.match(/^\/jupyter-user-[^\/]+\//)?.[0];
  if (!base) return 'not-a-pod-page:' + location.pathname;

  const xhr = (method, url, body, timeout = 15000) =>
    new Promise((resolve, reject) => {
      const x = new XMLHttpRequest();
      x.open(method, url, true);
      x.timeout = timeout;
      if (body) x.setRequestHeader('Content-Type', 'application/json');
      x.onload = () => resolve({ status: x.status, text: x.responseText });
      x.onerror = () => reject(new Error('xhr error ' + url));
      x.ontimeout = () => reject(new Error('xhr timeout ' + url));
      x.send(body ? JSON.stringify(body) : null);
    });

  let ker;
  // 1) 找已有的 idle/dead kernel
  const list = await xhr('GET', base + 'api/kernels');
  if (list.status === 200) {
    const ks = JSON.parse(list.text);
    ker = ks.find((k) => k.name && k.name.includes('python')) || ks[0];
  }
  // 2) 没有就新建
  if (!ker) {
    const r = await xhr('POST', base + 'api/kernels', { name: 'python3' });
    if (r.status !== 201 && r.status !== 200) return 'create fail ' + r.status + ' ' + r.text.slice(0, 200);
    ker = JSON.parse(r.text);
  }

  const kid = ker.id;
  const wsProto = location.protocol === 'https:' ? 'wss:' : 'ws:';
  const wsUrl = `${wsProto}//${location.host}${base}api/kernels/${kid}/channels`;

  let ws;
  let ready = false;
  const pending = new Map();   // msgId -> {resolve, reject, out}
  let msgSeq = 0;

  const openWs = () =>
    new Promise((resolve, reject) => {
      ws = new WebSocket(wsUrl);
      ws.onopen = () => { ready = true; resolve(); };
      ws.onerror = () => reject(new Error('ws error'));
      ws.onclose = () => { ready = false; };
      ws.onmessage = (ev) => {
        let m;
        try { m = JSON.parse(ev.data); } catch { return; }
        if (m.parent_header && m.parent_header.msg_id && pending.has(m.parent_header.msg_id)) {
          const p = pending.get(m.parent_header.msg_id);
          if (m.msg_type === 'stream') p.out.push(m.content.text);
          else if (m.msg_type === 'execute_result' || m.msg_type === 'display_data') {
            if (m.content.data && m.content.data['text/plain']) p.out.push(m.content.data['text/plain']);
          } else if (m.msg_type === 'error') {
            p.out.push('ERR ' + (m.content.ename || '') + ': ' + (m.content.evalue || ''));
          } else if (m.msg_type === 'execute_reply') {
            pending.delete(m.parent_header.msg_id);
            p.resolve(p.out.join(''));
          }
        }
      };
    });

  await openWs();

  window.__nb = {
    kid,
    base,
    exec(code, timeoutMs = 120000) {
      return new Promise((resolve, reject) => {
        if (!ready) { reject(new Error('ws not ready')); return; }
        const id = 'm' + (++msgSeq);
        pending.set(id, { resolve, reject, out: [] });
        const payload = {
          header: { msg_id: id, username: 'x', session: kid, msg_type: 'execute_request', version: '5.3', date: new Date().toISOString() },
          parent_header: {},
          metadata: {},
          content: { code, silent: false, store_history: false, user_expressions: {}, allow_stdin: false, stop_on_error: false },
          channel: 'shell'
        };
        ws.send(JSON.stringify(payload));
        setTimeout(() => {
          if (pending.has(id)) {
            pending.delete(id);
            reject(new Error('exec timeout ' + timeoutMs));
          }
        }, timeoutMs);
      });
    }
  };

  return 'ok base=' + base + ' kid=' + kid;
})()
