# Evaluation protocol (for the evaluator) — v5

You are measuring how well a model writes a brand-new language (Tern) versus Python.

## What you may read
- Before your attempt-1 files are frozen: ONLY `vN/SPEC.md` for the Tern version under test, the `problem.md` files of the set
  under test, this file and `README.md`. Do NOT read test files (`.in` or `.out`), `tools/*.py`, `compiler/`, any `vN/` other
  than the SPEC.md under test, `CHANGES.md`, `PLAN-*.md`, `private/`, or other runs in `eval/`.
- The test runner's rules, so you don't need its source: exact output match, except that trailing spaces on each line
  and trailing blank lines are ignored; 10 s limit per test (both languages use the same machine).
- After freezing attempt 1 you may run anything and read test inputs; still do not read `private/` or `.out` files.

## Setup (once per machine)
```
apt-get install -y gcc libgc-dev libgmp-dev libpcre2-dev   # if missing
sh compiler/build.sh          # builds the Tern compiler from its C seed (~20 s)
sh vN/tern prog.tn < in.txt   # compile (cached) and run one program
```
Compile errors print `tern: FILE:LINE: ...` with the source line; runtime errors print the line too.

## Sets
- `bench5/` (10 problems) then `bench4/` (10 problems): the same sets as v4, so v5 compares directly with eval/v4-run1-b5
  and eval/v4-run1-b4. Known tilts, stated so nobody reads them as language effects: m02 and m05 are heavy on
  recursion/compute (helps a compiled language with no recursion limit); m04 (calendar dates) and m09 (decimal
  arithmetic) favour Python's standard library. Run time depends on the algorithm chosen (in v4, m05's Python solution was
  bit-parallel and its Tern one looped over cells); say in FEEDBACK.md when the two solutions use different algorithms.
- `bench3/` (10), `bench2/` (15), `bench/` (25) — optional.
Use `--set bench5` etc. with the runner, each set in its own RUN dir (`eval/v5-run1-b5`, `eval/v5-run1-b4`).
Tern v5 accepts most Python as written; write whatever Tern you would naturally write from the spec, Python-style or short forms.

## Sessions (new in v5)
One session per language, so algorithms and habits are not shared. The Tern session writes only `RUN/tern/`. The Python
baseline is either a fresh Python-only session writing `RUN/py/`, or, if none is run, a copy of the v4 Python solutions
(`cp -r eval/v4-run1-b5/py RUN/py`, same for b4) made after the Tern attempt 1 is frozen; say which in FEEDBACK.md.
First-try pass is the headline accuracy number.

Let RUN = `/mnt/project-files/llm-lang/eval/<run-name>` (e.g. `eval/v5-run1-b5`).

## Step 1 — first attempts, written cold (no execution, no tests)
For every problem in the set, write `RUN/tern/attempt1/<key>.tn` and `RUN/py/attempt1/<key>.py`
(plain Python 3 standard library, stdin → stdout).
- One language per session (see Sessions). If one session must do both, alternate which language you write first
  (odd-numbered problems Tern first) and write each file fresh, not by translating, and say so in FEEDBACK.md.
- Write each solution with its own file-write call, in problem order (the file timestamps are the timing proxy, see below).
- Write each solution once, as you naturally would. No golfing. Comments are fine (metrics ignore them).
- A pre-run edit to your own attempt-1 file counts as part of attempt 1; note it in log.md.

## Step 2 — run tests
```
python3 tools/runtests.py --set SET --lang tern --dir RUN/tern/attempt1   # runs the newest vN/tern
python3 tools/runtests.py --set SET --lang py   --dir RUN/py/attempt1
```

## Step 3 — fix rounds (at most 3 more attempts per problem)
For attempt N+1, copy the previous attempt dir to `attemptN+1/`, change only the failing solutions using the runner's feedback
(you may run `sh vN/tern` on your own inputs), rerun the tests there. Stop at attempt4.
Log every failure in `RUN/log.md`: problem, language, attempt, category
(syntax / wrong builtin or API / semantics misunderstanding / algorithm bug / performance / output format / spec misread), one-line cause.

## Step 4 — metrics and feedback
```
python3 tools/metrics.py RUN --spec vN/SPEC.md
```
Metrics reported (all tokens = legacy Claude BPE, comments removed):
- first-try pass, final pass, mean attempts to pass
- tokens per solution (final) and Tern total incl. the spec; break-even number of problems per context
- generation-speed proxy: output tokens (decode time is roughly linear in them), and tokens-to-first-pass
  (all attempts' tokens until the first passing one). `write_gap_median_s` (time between consecutive file writes) is a noisy
  wall-clock proxy that includes thinking time; it is meaningless if files are written in one batch.
  A file copied unchanged into a later attempt is not counted again.
- `runtime_final_total_s`: summed run time of the final solutions (slowest test each). The runner compiles each Tern
  program before timing, so this is run time only.
Then write `RUN/FEEDBACK.md`: what was hard/ambiguous in the spec (quote it), Python habits that leaked, what you wished for
(with the problem), where Tern helped or hurt, confidence 1–5 per language, and problems with this protocol.
