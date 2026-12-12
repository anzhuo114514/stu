import json, subprocess
out = {}
r = subprocess.run(
    "python -m pip install -q ftfy beautifulsoup4 requests tornado pyyaml fastapi uvicorn "
    "albumentations voluptuous imagesize tensorboard safetensors pytorch_lightning toml 2>&1 | tail -3",
    shell=True, capture_output=True, text=True, timeout=420)
out["pip"] = (r.stdout + r.stderr).strip()[-400:]
c = subprocess.run("python -c 'import ftfy; print(\"ftfy ok\")'",
                   shell=True, capture_output=True, text=True, timeout=60)
out["check"] = c.stdout.strip() or c.stderr.strip()[-200:]
print(json.dumps(out, ensure_ascii=False, indent=1))
