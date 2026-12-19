# Contributing to Tern

Thanks for your interest. Tern is an experiment in a programming language designed to be written by LLMs, and outside eyes help a lot. Anyone is welcome.

## Ways to help
- **Report an issue.** A compiler or runtime bug, a confusing rule in the spec, or a program that fails when it shouldn't. Include the `.tn` program, the input, and what you expected.
- **Send a pull request.** Fixes, runtime speedups, clearer error messages, more tests. Keep each PR to one change.
- **Add a benchmark problem.** Make a directory like `bench/problems/NN-name/` with a `problem.md` (read stdin, write stdout, exact output format) and a `tests/` folder of `NN.in` / `NN.out` pairs. Cover edge cases and at least one large input.
- **Propose a language idea.** Open an issue that explains what a model gets wrong today and how the change would help. Token counts or pass-rate numbers are a plus.

## Good first issues
These come from the evaluation feedback and the list of known gaps in `CHANGES.md` and `v5/SPEC.md`:
- Spec wording: say whether a non-function variable (for example `lines`) changes what a dot call like `IN.lines` means.
- Spec wording: list the escapes that are known (`\b`, `\f`, ...) instead of only "unknown escapes keep the backslash".
- `json.dumps` / `tojson`: document `ensure_ascii` in the spec (the v5 evaluator could not tell it was supported and wrote its own serializer).
- `finally` should also run when its exception goes uncaught.
- Python features still missing: `with`, `*args`/`**kw` parameters, iterator objects (`__next__`, `iter()`), `decimal`.
- Subclassing `json.JSONDecoder` (the one evaluator Python solution that does not yet run unchanged).
- New benchmark problems built on places where Python habitually breaks (recursion limit, int-to-str digit limit, `[[0]*n]*m` aliasing, float formatting).

## Getting started
```
sh compiler/build.sh                 # builds the compiler from its C seed (needs gcc, libgc, libgmp, libpcre2)
sh v5/tern prog.tn < input.txt       # compile and run a program
python3 tools/runtests.py --set bench --lang tern --dir SOLDIR   # run solutions against the tests
```
The language reference is `v5/SPEC.md`, and `CHANGES.md` explains why each version changed.

## Compiler changes
The compiler is written in Tern (`compiler/ternc.tn`) and bootstraps from a C seed. If you change `ternc.tn`, run `sh compiler/build.sh --update-seed` so the seed stays in sync, and check that the build still reaches its fixed point.

## Ground rules
Be kind and constructive. Discuss large changes in an issue before writing a lot of code.
