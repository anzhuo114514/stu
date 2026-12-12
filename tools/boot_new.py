import json, os, subprocess, time
out = {}
def sh(c, t=120):
    r = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=t)
    return ((r.stdout or "") + (r.stderr or "")).strip()[-600:]
out["disk"] = sh("df -h /workload | tail -1")
out["workload"] = sh("ls /workload 2>&1 | head -8")
if not os.path.exists("/workload/stu/bootstrap.sh"):
    out["clone"] = sh("cd /workload && rm -rf stu && git clone --depth 1 https://github.com/anzhuo114514/stu.git stu 2>&1 | tail -2", 240)
else:
    # 确保拿到最新训练脚本
    out["pull"] = sh("cd /workload/stu && git pull 2>&1 | tail -2", 120)
if os.path.exists("/workload/stu/bootstrap.sh"):
    open("/workload/bootstrap.log", "w").close()
    subprocess.Popen(["bash", "/workload/stu/bootstrap.sh"],
                     stdout=open("/workload/bootstrap.log", "w"),
                     stderr=subprocess.STDOUT, start_new_session=True)
    time.sleep(3)
    out["bootstrap"] = "started"
    out["log_head"] = sh("head -8 /workload/bootstrap.log")
print(json.dumps(out, ensure_ascii=False, indent=1))
