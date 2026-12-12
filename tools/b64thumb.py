import base64, io, json, sys
from PIL import Image
src = "/workload/inference/outputs/soyo_daily_02_00001_.png"
im = Image.open(src).convert("RGB")
w, h = im.size
tw = 1000
im2 = im.resize((tw, int(h * tw / w)), Image.LANCZOS)
buf = io.BytesIO()
im2.save(buf, "JPEG", quality=90, optimize=True)
b = buf.getvalue()
sys.stdout.write(json.dumps({"src": [w, h], "thumb": im2.size, "bytes": len(b), "b64": base64.b64encode(b).decode()}))
