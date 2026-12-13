// __ARG__ = token。用 fetch（XHR 在此环境不可靠）建 kernel 通道。
(async () => {
  const tok = __ARG__;
  const base = location.pathname.match(/^\/jupyter-user-[^\/]+\//)?.[0];
  if (!base) return 'not-a-pod-page:' + location.pathname;
  const q = (p) => p + (p.includes('?') ? '&' : '?') + 'token=' + tok;

  const jget = async (p, opts) => {
    const r = await fetch(q(base + p), Object.assign({ signal: AbortSignal.timeout(12000) }, opts || {}));
    const t = await r.text();
    return { status: r.status, text: t };
  };

  let ks = [];
  const list = await jget('api/kernels');
  if (list.status === 200) { try { ks = JSON.parse(list.text); } catch (e) { } }
  let ker = ks.find((k) => k.execution_state === 'idle' || k.execution_state === 'starting') || ks[0];
  if (!ker) {
    const r = await jget('api/kernels', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name: 'python3' })
    });
    if (r.status !== 201) return 'create fail ' + r.status + ' ' + r.text.slice(0, 200);
    ker = JSON.parse(r.text);
  }
  const kid = ker.id;

  const wsProto = location.protocol === 'https:' ? 'wss:' : 'ws:';
  const wsUrl = `${wsProto}//${location.host}${q(base + 'api/kernels/' + kid + '/channels')}`;

  let ws, ready = false;
  const pending = new Map();
  let seq = 0;

  await new Promise((resolve, reject) => {
    ws = new WebSocket(wsUrl);
    ws.onopen = () => { ready = true; resolve(); };
    ws.onerror = () => reject(new Error('ws error'));
    ws.onclose = () => { ready = false; };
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
        pending.delete(pid);
        p.resolve(p.out.join(''));
      }
    };
    setTimeout(() => reject(new Error('ws open timeout')), 15000);
  });

  window.__nb = {
    kid, base, token: tok,
    exec(code, timeoutMs = 120000) {
      return new Promise((resolve, reject) => {
        if (!ready) { reject(new Error('ws not ready')); return; }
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
  return 'ok kid=' + kid;
})()
