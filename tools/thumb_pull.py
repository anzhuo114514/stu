import base64, io, json, os, sys
from PIL import Image
p = open("/tmp/pullpath").read().strip()
im = Image.open(p).convert("RGB")
w, h = im.size
tw = 1100
im2 = im.resize((tw, int(h * tw / w)), Image.LANCZOS)
buf = io.BytesIO()
im2.save(buf, "JPEG", quality=92, optimize=True)
b = buf.getvalue()
sys.stdout.write(json.dumps({"name": os.path.basename(p), "src": [w, h], "thumb": list(im2.size),
                             "bytes": len(b), "b64": base64.b64encode(b).decode()}))
