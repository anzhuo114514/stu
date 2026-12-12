import json, os, subprocess

out = {}
def sh(c, t=300, cwd=None):
    try:
        r = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=t, cwd=cwd)
        return ((r.stdout or "") + (r.stderr or "")).strip()[:1500]
    except Exception as e:
        return "EXC " + str(e)[:200]

# 1) 拉中转仓
out["stu"] = sh("cd /workload && rm -rf stu && git clone --depth 1 https://github.com/anzhuo114514/stu.git stu 2>&1 | tail -3; ls /workload/stu/tools 2>/dev/null | head -6")

# 2) ComfyUI 版本与远端状态
R = "/workload/ComfyUI"
out["remote"] = sh("git -C %s remote -v | head -2; git -C %s branch --show-current; git -C %s log -1 --format='%%h %%ad %%s' --date=short" % (R, R, R))
out["dirty"] = sh("git -C %s status --short | head -10" % R)
out["fetch"] = sh("git -C %s fetch --depth 1 origin 2>&1 | tail -4" % R, 300)
out["behind"] = sh("git -C %s log --oneline HEAD..origin/HEAD 2>/dev/null | head -5; echo '---'; git -C %s rev-list --count HEAD..origin/HEAD 2>/dev/null" % (R, R))
out["latest"] = sh("git -C %s log -1 --format='%%h %%ad %%s' --date=short origin/HEAD 2>/dev/null" % R)

print(json.dumps(out, ensure_ascii=False, indent=1))
