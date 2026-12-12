window.__nb = (() => {
  const base = '/jupyter-user-261212125611-1f03bfb5/';
  const kid = '2f76edb0-0808-4f1e-97cf-c0609a2e2f4b';
  const url =
    (location.protocol === 'https:' ? 'wss://' : 'ws://') +
    location.host +
    base +
    'api/kernels/' +
    kid +
    '/channels';

  let ws = null;
  let ready = null;
  let seq = 0;
  const waiters = new Map();

  function connect() {
    if (ready) return ready;
    ready = new Promise((resolve, reject) => {
      ws = new WebSocket(url);
      const t = setTimeout(() => reject(new Error('ws open timeout')), 15000);
      ws.onopen = () => {
        clearTimeout(t);
        resolve();
      };
      ws.onerror = () => reject(new Error('ws error'));
      ws.onclose = () => {
        ready = null;
        ws = null;
      };
      ws.onmessage = (ev) => {
        let m;
        try { m = JSON.parse(ev.data); } catch { return; }
        const pid = m.parent_header && m.parent_header.msg_id;
        const w = pid && waiters.get(pid);
        if (!w) return;
        if (m.msg_type === 'stream') w.out.push(m.content.text);
        else if (m.msg_type === 'execute_result' || m.msg_type === 'display_data') {
          const d = m.content.data || {};
          if (d['text/plain'] !== undefined) w.out.push(d['text/plain']);
        } else if (m.msg_type === 'error') {
          w.out.push('ERROR ' + m.content.ename + ': ' + m.content.evalue + '\n' + (m.content.traceback || []).join('\n'));
        } else if (m.msg_type === 'execute_reply') {
          w.done();
        }
      };
    });
    return ready;
  }

  async function exec(code, timeout = 180000) {
    await connect();
    const id = 'lan-' + (++seq) + '-' + Date.now();
    const out = [];
    const p = new Promise((resolve, reject) => {
      const t = setTimeout(() => {
        waiters.delete(id);
        reject(new Error('kernel timeout ' + timeout + 'ms'));
      }, timeout);
      waiters.set(id, {
        out,
        done: () => {
          clearTimeout(t);
          waiters.delete(id);
          resolve(out.join(''));
        }
      });
    });
    ws.send(
      JSON.stringify({
        header: {
          msg_id: id,
          username: 'lan',
          session: 'lan-session',
          msg_type: 'execute_request',
          version: '5.3'
        },
        parent_header: {},
        metadata: {},
        content: {
          code,
          silent: false,
          store_history: false,
          user_expressions: {},
          allow_stdin: false,
          stop_on_error: true
        },
        channel: 'shell'
      })
    );
    return p;
  }

  return { exec, base, kid, state: () => (ws ? ws.readyState : -1) };
})();
'ok state=' + window.__nb.state();
