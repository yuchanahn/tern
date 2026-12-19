#!/usr/bin/env python3
"""setup.py ROUND TASK... : make fresh worker dirs for both sides."""
import os, sys, shutil, subprocess, json, glob
H = "/home/user/harness"; BASE = "/home/user/base"
TB = os.environ.get("TOOLCHAIN", os.path.expanduser("~/.tern-build"))
TI_SRC = os.environ.get("TI_BIN", TB + "/ti")
ORDER = "errors lexer nodes parser values formatter functions evaluator storage executor main".split()

def sh(cmd, cwd=None, inp=None):
    r = subprocess.run(cmd, cwd=cwd, input=inp, capture_output=True, text=True)
    if r.returncode: raise SystemExit(f"{cmd}: {r.stdout}{r.stderr}")
    return r.stdout

RUN_TESTS = r'''#!/usr/bin/env python3
"""Run tests/*.sql through minidb and compare with tests/*.out.
Usage: python3 run_tests.py [NAME_SUBSTRING]"""
import subprocess, sys, glob, os, difflib
here = os.path.dirname(os.path.abspath(__file__))
pat = sys.argv[1] if len(sys.argv) > 1 else ""
fails = 0; total = 0
for sql in sorted(glob.glob(os.path.join(here, "tests", "*.sql"))):
    name = os.path.basename(sql)[:-4]
    if pat not in name: continue
    total += 1
    with open(sql) as f:
        r = subprocess.run([sys.executable, "-m", "minidb"], stdin=f, capture_output=True, text=True, cwd=here)
    exp = open(sql[:-4] + ".out").read()
    got = r.stdout + r.stderr
    if got != exp:
        fails += 1
        print("FAIL", name)
        d = list(difflib.unified_diff(exp.splitlines(), got.splitlines(), "expected", "got", lineterm=""))
        print("\n".join(d[:30]))
print(f"{total - fails}/{total} passed")
sys.exit(1 if fails else 0)
'''

def tests_for(task):
    ts = sorted(glob.glob(f"{BASE}/tests/*.sql"))
    ts += sorted(glob.glob(f"{H}/tasks/{task}/visible/*.sql"))
    return ts

def setup_py(d, task):
    repo = d + "/repo"; os.makedirs(repo + "/tests")
    shutil.copytree(f"{BASE}/py/minidb", repo + "/minidb", ignore=shutil.ignore_patterns("__pycache__"))
    for sql in tests_for(task):
        shutil.copy(sql, repo + "/tests/"); shutil.copy(sql[:-4] + ".out", repo + "/tests/")
    open(repo + "/run_tests.py", "w").write(RUN_TESTS)
    open(repo + "/.gitignore", "w").write("__pycache__/\n")
    sh(["git", "init", "-q"], repo); sh(["git", "add", "-A"], repo)
    sh(["git", "-c", "user.name=w", "-c", "user.email=w@x", "commit", "-qm", "start"], repo)

def setup_tn(d, task):
    src = d + "/.src"; os.makedirs(src + "/minidb"); os.makedirs(src + "/checks")
    files = []
    for m in ORDER:
        lines = [l for l in open(f"{BASE}/py/minidb/{m}.py").read().split("\n") if not l.startswith("from minidb.")]
        open(f"{src}/minidb/{m}.tn", "w").write("\n".join(lines)); files.append(f"minidb/{m}.tn")
    open(f"{src}/minidb/run.tn", "w").write("main()\n"); files.append("minidb/run.tn")
    cases = []
    for sql in tests_for(task):
        n = os.path.basename(sql)[:-4]
        shutil.copy(sql, f"{src}/checks/{n}.sql"); shutil.copy(sql[:-4] + ".out", f"{src}/checks/{n}.out")
        cases.append({"name": n, "input": f"checks/{n}.sql", "expect": f"checks/{n}.out"})
    open(f"{src}/checks/cases.json", "w").write(json.dumps(cases, indent=1) + "\n")
    spec = subprocess.run([TB + "/ti", "--db", "/home/user/tern/tern.db", "export", "SPEC.md"], capture_output=True, text=True).stdout
    open(f"{src}/TERN.md", "w").write(spec)
    tc = d + "/toolchain"; os.makedirs(tc)
    for f in ["tnc", "tern", "ti", "rt.tn", "rt_win.tn"]: shutil.copy(f"{TB}/{f}", tc)
    shutil.copy(TI_SRC, d + "/ti")
    os.makedirs(d + "/tmp")
    open(d + "/ti.conf", "w").write(f"TERN_DB={d}/tern.db\nTERN_BUILD={tc}\nTI_LOG={d}/calls.jsonl\nTI_AGENT=worker\nTERN_AUTHOR=worker\n")
    sh([d + "/ti", "--db", d + "/tern.db", "import", src], d)
    sh([d + "/ti", "meta", "build", json.dumps({"programs": {"main": files}})], d)
    sh([d + "/ti", "commit", "-m", "build recipe"], d)
    shutil.rmtree(src)
    if os.path.exists(d + "/calls.jsonl"): os.remove(d + "/calls.jsonl")

if __name__ == "__main__":
    rnd = sys.argv[1]
    for task in sys.argv[2:]:
        for side in ["py", "tn"]:
            d = f"/work/{rnd}/{task}-{side}"
            if os.path.exists(d): shutil.rmtree(d)
            os.makedirs(d)
            (setup_py if side == "py" else setup_tn)(d, task)
            print("ready", d)
