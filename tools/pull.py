import base64, json, os, sys
p = open("/tmp/pullpath").read().strip()
b = open(p, "rb").read()
sys.stdout.write(json.dumps({"name": os.path.basename(p), "bytes": len(b), "b64": base64.b64encode(b).decode()}))
