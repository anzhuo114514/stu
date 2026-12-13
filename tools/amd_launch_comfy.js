(async () => {
  const r = await fetch('/launch', {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify({
      workshop_type: 'tutorial-t2v-comfyui-api-mode-instinct',
      entry_point: 'tutorials',
      passcode: ''
    })
  });
  return JSON.stringify({ status: r.status, body: (await r.text()).slice(0, 300) });
})()
