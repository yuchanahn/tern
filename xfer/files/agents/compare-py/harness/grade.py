#!/usr/bin/env python3
"""grade.py ROUND TASK... : grade both sides on base + visible + hidden tests; print JSON lines."""
import os, sys, subprocess, glob, json, tempfile
H = "/home/user/harness"; BASE = "/home/user/base"; TB = os.environ.get("TOOLCHAIN", os.path.expanduser("~/.tern-build"))

def tests(task):
    out = {}
    out["base"] = sorted(glob.glob(f"{BASE}/tests/*.sql"))
    out["visible"] = sorted(glob.glob(f"{H}/tasks/{task}/visible/*.sql"))
    out["hidden"] = sorted(glob.glob(f"{H}/tasks/{task}/hidden/*.sql"))
    return out

def run_all(cmd, cwd, task):
    res = {}
    for k, ts in tests(task).items():
        ok = 0; bad = []
        for sql in ts:
            try:
                r = subprocess.run(cmd, stdin=open(sql), capture_output=True, text=True, cwd=cwd, timeout=30)
                got = r.stdout + r.stderr
            except Exception as e:
                got = "TIMEOUT"
            if got == open(sql[:-4] + ".out").read(): ok += 1
            else: bad.append(os.path.basename(sql)[:-4])
        res[k] = [ok, len(ts), bad]
    return res

def grade(rnd, task):
    d = f"/work/{rnd}"
    py = run_all(["python3", "-m", "minidb"], f"{d}/{task}-py/repo", task)
    gc = subprocess.run(["git", "status", "--porcelain"], cwd=f"{d}/{task}-py/repo", capture_output=True, text=True).stdout.strip()
    ncommits = subprocess.run(["git", "rev-list", "--count", "HEAD"], cwd=f"{d}/{task}-py/repo", capture_output=True, text=True).stdout.strip()
    py["committed"] = (gc == "" and ncommits != "1")
    tn_dir = f"{d}/{task}-tn"; exe = tempfile.mktemp()
    env = dict(os.environ, TERN_DB=tn_dir + "/tern.db", TERN_BUILD=TB, TI_LOG="/dev/null")
    b = subprocess.run([TB + "/ti", "build", "main", "-o", exe], env=env, capture_output=True, text=True, cwd="/tmp")
    if b.returncode == 0: tn = run_all([exe], "/tmp", task)
    else: tn = {"build_error": (b.stdout + b.stderr)[-500:]}
    st = subprocess.run([TB + "/ti", "status"], env=env, capture_output=True, text=True, cwd="/tmp").stdout.strip()
    tn["committed"] = st.endswith(" 0 changes")
    print(json.dumps({"round": rnd, "task": task, "py": py, "tn": tn}))

for t in sys.argv[2:]: grade(sys.argv[1], t)
