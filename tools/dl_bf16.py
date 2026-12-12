import json, os, subprocess, urllib.request
DM="/workload/ComfyUI/models/diffusion_models"
dest=os.path.join(DM,"qwen_image_edit_2511_bf16.safetensors")
URL="https://huggingface.co/Comfy-Org/Qwen-Image-Edit_ComfyUI/resolve/main/split_files/diffusion_models/qwen_image_edit_2511_bf16.safetensors"
if os.path.exists(dest) and os.path.getsize(dest)>1e10:
    print(json.dumps({"skip": round(os.path.getsize(dest)/1e9,2)}))
else:
    try:
        req=urllib.request.Request(URL,method="HEAD",headers={"user-agent":"Mozilla/5.0"})
        with urllib.request.urlopen(req,timeout=25) as r:
            ln=int(r.headers.get("content-length") or 0)
    except Exception as e:
        ln=-1
        print(json.dumps({"head_err":str(e)[:80]}))
    if ln>1e10:
        lf=open(dest+".log","w")
        p=subprocess.Popen(["curl","-sL","-C","-","--retry","5","--retry-delay","3","-o",dest,URL],stdout=lf,stderr=subprocess.STDOUT,start_new_session=True)
        print(json.dumps({"pid":p.pid,"gb":round(ln/1e9,2)}))
    else:
        print(json.dumps({"status":"HEAD FAIL","len":ln}))
