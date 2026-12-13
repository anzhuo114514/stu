// 在 notebooks.amd.com 页面里执行，直接用页面会话发请求。
// __ARG__ = notebook_url 字符串
(async () => {
  const url = __ARG__;
  try {
    const r = await fetch('/launch_with_notebook', {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ notebook_url: url })
    });
    const t = await r.text();
    return JSON.stringify({ status: r.status, body: t });
  } catch (e) {
    return JSON.stringify({ err: String(e && e.message || e) });
  }
})()
