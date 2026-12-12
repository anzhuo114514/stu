import json, os
M="/workload/ComfyUI/models"
r={}
for d in ["checkpoints","loras"]:
    p=os.path.join(M,d)
    if os.path.isdir(p):
        for f in sorted(os.listdir(p)):
            if f.endswith(".safetensors"):
                r[f]=round(os.path.getsize(os.path.join(p,f))/1e9,2)
print(json.dumps(r,ensure_ascii=False,indent=1))
