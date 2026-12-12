import base64, os, json, sys
src = "/workload/inference/outputs/soyo_daily_01_00001_.png"
data = base64.b64encode(open(src, "rb").read()).decode()
ofi = "/tmp/b64off.txt"
off = int(open(ofi).read()) if os.path.exists(ofi) else 0
size = 700000
chunk = data[off:off + size]
open(ofi, "w").write(str(off + size))
sys.stdout.write(json.dumps({"off": off, "total": len(data), "chunk": chunk}))
