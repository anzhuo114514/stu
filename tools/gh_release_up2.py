import json, os, subprocess
TOK = os.environ.get("GH_TOK", "")
REPO = "anzhuo114514/stu"
TAG = "soyo-lora-v1"
RID = 479706337
AUTH = "Authorization: Bearer %s" % TOK
def sh(c, t=60):
    r = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=t)
    return ((r.stdout or "") + (r.stderr or "")).strip()
out = {}
for s in [1600, 1200]:
    pass  # 已传
for s in [800, 400]:
    f = "/workload/train/model/soyo_kohaku_v1-step0000%04d.safetensors" % s
    name = os.path.basename(f)
    r = sh('curl -s -m 600 -X POST -H "%s" -H "content-type: application/octet-stream" '
           '--data-binary @%s "https://uploads.github.com/repos/%s/releases/%s/assets?name=%s" | tail -c 160'
           % (AUTH, f, REPO, RID, name), 610)
    out[name] = ("ok" if "browser_download_url" in r else r[-140:])
print(json.dumps(out, ensure_ascii=False, indent=1))
