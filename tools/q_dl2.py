import json, os, subprocess
M="/workload/ComfyUI/models"
r={}
for d in ["checkpoints","loras"]:
    p=os.path.join(M,d)
    if os.path.isdir(p):
        for f in sorted(os.listdir(p)):
            if f.endswith(".safetensors"):
                r[f]=round(os.path.getsize(os.path.join(p,f))/1e9,2)
r["curl_alive"]=subprocess.run("pgrep -af 'curl.*safetensors' | wc -l",shell=True,capture_output=True,text=True).stdout.strip()
print(json.dumps(r,ensure_ascii=False,indent=1))
