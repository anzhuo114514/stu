import json, subprocess

def sh(c):
    p = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=30)
    return (p.stdout + p.stderr).strip()[:800]

print(json.dumps({
    "q": sh("curl -s -m 5 http://127.0.0.1:8189/queue | head -c 200"),
    "files": sh("ls -lh /workload/inference/outputs | grep cc_ | tail -8"),
    "n": sh("ls /workload/inference/outputs 2>/dev/null | grep -c '^cc_' || echo 0"),
}, ensure_ascii=False, indent=1))
