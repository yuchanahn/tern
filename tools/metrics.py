#!/usr/bin/env python3
"""Summarise an evaluation run.
  python3 tools/metrics.py RUNDIR [--spec PATH/SPEC.md]
Expects RUNDIR/tern/attemptN/<key>.tn and RUNDIR/py/attemptN/<key>.py, each attempt dir holding the
results-<lang>.json written by runtests.py. Token counts use tools/tok.py (legacy Claude BPE).
Writes RUNDIR/metrics.json and RUNDIR/metrics.md."""
import json, os, re, sys, io, tokenize
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tok

def strip_comments(src, lang):
    if lang == "py":
        try:
            out = []
            for t in tokenize.generate_tokens(io.StringIO(src).readline):
                if t.type == tokenize.COMMENT: continue
                out.append(t)
            s = tokenize.untokenize(out)
        except Exception:
            s = src
    else:  # Tern: '#' outside strings
        lines = []
        for l in src.split("\n"):
            q = None; cut = len(l); i = 0
            while i < len(l):
                c = l[i]
                if q:
                    if c == "\\": i += 1
                    elif c == q: q = None
                elif c in "\"'": q = c
                elif c == "#": cut = i; break
                i += 1
            lines.append(l[:cut].rstrip())
        s = "\n".join(lines)
    return "\n".join(l for l in s.split("\n") if l.strip()) + "\n"

def attempts(run, lang):
    d = os.path.join(run, lang)
    if not os.path.isdir(d): return []
    return sorted((int(m.group(1)), os.path.join(d, n)) for n in os.listdir(d) if (m := re.fullmatch(r"attempt(\d+)", n)))

def main():
    if len(sys.argv) < 2 or sys.argv[1].startswith("-") or not os.path.isdir(sys.argv[1]):
        print(__doc__); sys.exit(0 if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help") else 2)
    run = sys.argv[1]
    spec = sys.argv[sys.argv.index("--spec") + 1] if "--spec" in sys.argv else None
    out = {"problems": {}, "summary": {}}
    for lang, ext in (("tern", ".tn"), ("py", ".py")):
        ats = attempts(run, lang)
        for n, d in ats:
            rp = os.path.join(d, f"results-{lang}.json")
            res = json.load(open(rp)) if os.path.exists(rp) else {}
            for f in sorted(os.listdir(d)):
                if not f.endswith(ext): continue
                k = f[:-len(ext)]; src = open(os.path.join(d, f)).read()
                e = out["problems"].setdefault(k, {}).setdefault(lang, {"attempts": {}})
                prev = e["attempts"].get(max(e["attempts"])) if e["attempts"] else None
                e["attempts"][n] = {"status": res.get(k, {}).get("status", "untested"),
                                    "max_time": res.get(k, {}).get("max_time"),
                                    "changed": prev is None or prev["src"] != src, "src": src,
                                    "tokens": tok.count(src), "tokens_nocomment": tok.count(strip_comments(src, lang)),
                                    "chars": len(src), "lines": src.count("\n"),
                                    "mtime": os.path.getmtime(os.path.join(d, f))}
    S = out["summary"]
    for lang in ("tern", "py"):
        rows = [p[lang] for p in out["problems"].values() if lang in p]
        if not rows: continue
        first = [r["attempts"][min(r["attempts"])] for r in rows]
        final = [r["attempts"][max(r["attempts"])] for r in rows]
        passed_at = [min([n for n, a in r["attempts"].items() if a["status"] == "pass"], default=None) for r in rows]
        S[lang] = {"problems": len(rows),
                   "first_try_pass": sum(a["status"] == "pass" for a in first),
                   "final_pass": sum(a["status"] == "pass" for a in final),
                   "mean_attempts_to_pass": round(sum(p for p in passed_at if p) / max(1, sum(1 for p in passed_at if p)), 2),
                   "tokens_first_total": sum(a["tokens_nocomment"] for a in first),
                   "tokens_final_total": sum(a["tokens_nocomment"] for a in final),
                   # a file copied unchanged into the next attempt dir is not new output, so it is not counted again
                   "tokens_all_attempts_total": sum(a["tokens_nocomment"] for r in rows for a in r["attempts"].values() if a["changed"]),
                   "runtime_final_total_s": round(sum(a["max_time"] or 0 for a in final), 2)}
    # tokens spent until first pass (sum over attempts 1..k) = output-token proxy for generation cost incl. fixes
    for lang in ("tern", "py"):
        if lang not in S: continue
        tot = 0
        for p in out["problems"].values():
            if lang not in p: continue
            a = p[lang]["attempts"]; k = min([n for n, x in a.items() if x["status"] == "pass"], default=max(a))
            tot += sum(a[n]["tokens_nocomment"] for n in a if n <= k and a[n]["changed"])
        S[lang]["tokens_to_first_pass_total"] = tot
    # wall-clock proxy: gap between consecutive attempt1 file writes (both languages interleaved), noisy
    ev = sorted((a["attempts"][1]["mtime"], lang) for p in out["problems"].values() for lang, a in p.items() if 1 in a["attempts"])
    gaps = {"tern": [], "py": []}
    for (t0, _), (t1, lang) in zip(ev, ev[1:]): gaps[lang].append(t1 - t0)
    for lang, g in gaps.items():
        if lang in S and g:
            g = sorted(g); S[lang]["write_gap_median_s"] = round(g[len(g) // 2], 1)
    if spec:
        st = tok.count(open(spec).read()); S["spec_tokens"] = st
        if "tern" in S:
            n = S["tern"]["problems"]
            S["tern"]["tokens_final_plus_spec"] = S["tern"]["tokens_final_total"] + st
            if "py" in S:
                saved = (S["py"]["tokens_final_total"] - S["tern"]["tokens_final_total"]) / max(1, n)
                S["breakeven_problems_per_context"] = round(st / saved, 1) if saved > 0 else None
    for p in out["problems"].values():
        for e in p.values():
            for a in e["attempts"].values(): a.pop("src", None)
    json.dump(out, open(os.path.join(run, "metrics.json"), "w"), indent=1)
    L = ["| problem | Tern tok | Py tok | ratio | Tern 1st | Py 1st | Tern tries | Py tries |", "|---|---|---|---|---|---|---|---|"]
    for k in sorted(out["problems"]):
        p = out["problems"][k]
        def g(lang, f):
            if lang not in p: return "-"
            a = p[lang]["attempts"]; return f(a)
        tt = g("tern", lambda a: a[max(a)]["tokens_nocomment"]); pt = g("py", lambda a: a[max(a)]["tokens_nocomment"])
        ratio = f"{tt / pt:.2f}" if isinstance(tt, int) and isinstance(pt, int) and pt else "-"
        f1 = lambda a: "ok" if a[min(a)]["status"] == "pass" else "FAIL"
        tries = lambda a: str(min([n for n, x in a.items() if x["status"] == "pass"], default="x"))
        L.append(f"| {k} | {tt} | {pt} | {ratio} | {g('tern', f1)} | {g('py', f1)} | {g('tern', tries)} | {g('py', tries)} |")
    L.append(""); L.append("Notes: tokens = legacy Claude BPE, comments and blank lines removed. Output tokens are the proxy for")
    L.append("generation time (decode time is roughly linear in output tokens). write_gap_median_s = median seconds between")
    L.append("consecutive attempt-1 file writes (includes thinking; noisy). breakeven = spec tokens / tokens saved per problem.")
    L.append("tokens_all_attempts_total and tokens_to_first_pass_total count a file only in attempts where it changed.")
    L.append("runtime_final_total_s = sum over problems of the slowest test's wall time in the final attempt.")
    L.append(""); L.append("```\n" + json.dumps(S, indent=1) + "\n```")
    open(os.path.join(run, "metrics.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))

if __name__ == "__main__":
    main()
