#!/usr/bin/env python3
"""Run solutions against bench tests.
  python3 tools/runtests.py --lang tern --dir SOLDIR [--tern PATH/tern.py] [problem-key ...]
  python3 tools/runtests.py --lang py   --dir SOLDIR [problem-key ...]
  --set bench (default, the 25 v0 problems) | bench2 (held-out trap set) | bench3 (language-risk set) | bench4 (rule-heavy set)
  --tern defaults to the newest vN/tern (native) or vN/tern.py; a path not ending in .py is run with sh
  (e.g. --tern compiler/tern, the native compiler driver)
Solutions are SOLDIR/<problem-key>.tn (Tern) or SOLDIR/<problem-key>.py (Python).
Output comparison ignores trailing spaces on each line and trailing blank lines.
Writes SOLDIR/results-<lang>.json."""
import argparse, json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
def newest_tern():
    vs = []
    for d in os.listdir(ROOT):
        if d[:1] == "v" and d[1:].isdigit():
            for f in ("tern", "tern.py"):  # v2+ ship a native runner `tern`; v0/v1 the Python interpreter
                if os.path.exists(os.path.join(ROOT, d, f)): vs.append((int(d[1:]), os.path.join(ROOT, d, f))); break
    return sorted(vs)[-1][1]

def norm(s):
    ls = [l.rstrip() for l in s.replace("\r\n", "\n").split("\n")]
    while ls and ls[-1] == "": ls.pop()
    return ls

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", choices=["tern", "py"], required=True)
    ap.add_argument("--dir", required=True)
    ap.add_argument("--tern", default=newest_tern())
    ap.add_argument("--set", default="bench")
    ap.add_argument("--timeout", type=float, default=10)
    ap.add_argument("keys", nargs="*")
    a = ap.parse_args()
    PROBS = os.path.join(ROOT, a.set, "problems")
    keys = a.keys or sorted(os.listdir(PROBS))
    ext = ".tn" if a.lang == "tern" else ".py"
    res = {}; npass = 0
    for k in keys:
        sol = os.path.join(a.dir, k + ext)
        if not os.path.exists(sol):
            res[k] = {"status": "missing"}; print(f"{k}: MISSING"); continue
        if a.lang == "tern":
            cmd = [sys.executable, a.tern, sol] if a.tern.endswith(".py") else ["sh", a.tern, sol]
            if not a.tern.endswith(".py"):  # compile once before timing, so max_time is run time only
                subprocess.run(["sh", a.tern, "--build", sol], capture_output=True, timeout=120)
        else:
            cmd = [sys.executable, sol]
        td = os.path.join(PROBS, k, "tests"); ok = True; detail = None; tmax = 0
        tests = sorted(f[:-3] for f in os.listdir(td) if f.endswith(".in"))
        for t in tests:
            inp = open(os.path.join(td, t + ".in")).read(); exp = open(os.path.join(td, t + ".out")).read()
            t0 = time.time()
            try:
                p = subprocess.run(cmd, input=inp, capture_output=True, text=True, timeout=a.timeout)
            except subprocess.TimeoutExpired:
                ok = False; detail = {"test": t, "kind": "timeout"}; break
            tmax = max(tmax, time.time() - t0)
            got = norm(p.stdout); want = norm(exp)
            if p.returncode != 0 or got != want:
                ok = False
                line = next((i for i in range(max(len(got), len(want)))
                             if i >= len(got) or i >= len(want) or got[i] != want[i]), None)
                detail = {"test": t, "kind": "error" if p.returncode else "wrong",
                          "stderr": p.stderr[-800:], "input_head": inp[:200],
                          "first_diff_line": line,
                          "expected": want[line] if line is not None and line < len(want) else None,
                          "got": got[line] if line is not None and line < len(got) else None}
                break
        res[k] = {"status": "pass" if ok else "fail", "tests": len(tests), "max_time": round(tmax, 2), "detail": detail}
        npass += ok
        print(f"{k}: {'PASS' if ok else 'FAIL'}" + ("" if ok else f"  [{detail['kind']} on test {detail['test']}]"
              + (f"\n    {detail.get('stderr','').strip()[:400]}" if detail.get('stderr') else "")
              + (f"\n    line {detail.get('first_diff_line')}: expected {detail.get('expected')!r} got {detail.get('got')!r}" if detail['kind'] == 'wrong' else "")))
    print(f"\n{npass}/{len(keys)} passed")
    json.dump(res, open(os.path.join(a.dir, f"results-{a.lang}.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
