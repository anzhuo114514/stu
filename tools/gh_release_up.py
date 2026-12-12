import json, os, subprocess, time

TOK = os.environ.get("GH_TOK", "")
REPO = "anzhuo114514/stu"
TAG = "soyo-lora-v1"
FILES = [
    "/workload/train/model/soyo_kohaku_v1-step00001600.safetensors",
    "/workload/train/model/soyo_kohaku_v1-step00001200.safetensors",
]
AUTH = "Authorization: Bearer %s" % TOK

def sh(c, t=60):
    r = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=t)
    return ((r.stdout or "") + (r.stderr or "")).strip()

out = {}
# 已有 release 就复用
rel = sh('curl -s -m 30 -H "%s" https://api.github.com/repos/%s/releases/tags/%s' % (AUTH, REPO, TAG), 60)
rid = None
try:
    j = json.loads(rel)
    if "id" in j:
        rid = j["id"]
        out["existing"] = True
except Exception:
    pass
if not rid:
    body = json.dumps({"tag_name": TAG, "name": "soyo lora kohaku v1", "body": "LoRA dim64 alpha32, 1600 steps, 19 pics, kohaku-xl-epsilon-rev2 base"})
    cr = sh('curl -s -m 30 -X POST -H "%s" -H "content-type: application/json" -d \'%s\' https://api.github.com/repos/%s/releases' % (AUTH, body.replace("'", "'\\''"), REPO), 60)
    try:
        rid = json.loads(cr)["id"]
    except Exception:
        out["create_err"] = cr[:300]
out["rid"] = rid

if rid:
    for f in FILES:
        name = os.path.basename(f)
        out[name] = "uploading"
        r = sh('curl -s -m 900 --max-time 900 -X POST -H "%s" -H "content-type: application/octet-stream" '
               '--data-binary @%s "https://uploads.github.com/repos/%s/releases/%s/assets?name=%s" | tail -c 300'
               % (AUTH, f, REPO, rid, name), 890)
        out[name] = r[-260:]
        out[name + "_size"] = round(os.path.getsize(f) / 1e9, 3)
print(json.dumps(out, ensure_ascii=False, indent=1))
