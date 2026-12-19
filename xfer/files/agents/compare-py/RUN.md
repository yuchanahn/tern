# Python files+git vs Tern structure+language: how a round is run

Paths are those of the run on 2026-12-20 (a Linux container); adjust H, BASE and /work.
1. Toolchain: `ti bootstrap --install` with TERN_BUILD set (setup.py reads TOOLCHAIN, default ~/.tern-build); ti binary under test in TI_BIN.
2. `python3 harness/setup.py ROUND agg alter cast` makes /work/ROUND/TASK-py (git repo of base/minidb + base tests + the task's visible tests + run_tests.py) and /work/ROUND/TASK-tn (tern.db imported from the same modules with local imports removed, checks/ with the same tests and cases.json, its own toolchain and ti, ti.conf with TI_LOG).
3. `python3 harness/mkprompt.py ROUND TASK SIDE > /work/ROUND/TASK-SIDE/TASK.md` (prompt-py.md or prompt-tn.md with the task's spec.md). Start six fresh sub-agents at once, same model, each told only: read TASK.md and do it.
4. Record each agent's total tokens, tool uses and duration (results/agent_usage.json), then `python3 harness/grade.py ROUND agg alter cast` (base, visible and hidden tests, built from the worker's repo or tern.db, plus whether the work is committed) and `python3 harness/logsum.py /work/ROUND/*-tn/calls.jsonl`.
5. Change ti/Tern on a branch, rebuild ti, run the next round with the new TI_BIN. Keep a change only if the next round supports it. Results: RESULTS.md.
