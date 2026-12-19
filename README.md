English | [한국어](README.ko.md) | [简体中文](README.zh-CN.md) | [日本語](README.ja.md) | [Español](README.es.md) | [Português](README.pt-BR.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Русский](README.ru.md)

# Tern: a programming language for LLMs and AI coding agents

**Tern is a programming language designed to be written by large language models (LLMs) and AI coding agents, not by people.** It is Python 3 compiled to native code through C, plus a few short forms that save tokens. The compiler is written in Tern itself and is self-hosting: it builds from a C seed with gcc alone and reproduces itself byte for byte.

The question behind it: if no human ever reads the code, what language lets a model write a correct program fastest, cheapest (fewest output tokens) and right on the first try? Each version of Tern (v0 to v5) was changed only in response to measured results from evaluation runs, and every run is in this repository.

- **Token-efficient:** Tern solutions were 2% to 23% shorter than the same model's Python in 9 of 11 evaluation runs (see Results).
- **Python-compatible:** 104 of 105 Python solutions written by evaluators run unchanged as Tern.
- **Native and fast:** compiled to C with a Boehm GC runtime and GMP big integers; no recursion limit, no int-digit limit.
- **Self-hosting compiler:** `compiler/ternc.tn` compiles itself to C and reaches a fixed point (stage 2 == stage 3).
- **Spec small enough for a prompt:** the whole v5 language reference (`v5/SPEC.md`) is about 1,800 tokens.

## Quick start
Needs gcc, libgc-dev, libgmp-dev and libpcre2-dev (Debian/Ubuntu: `apt install gcc libgc-dev libgmp-dev libpcre2-dev`).
```
git clone https://github.com/yuchanahn/tern && cd tern
sh compiler/build.sh             # builds the compiler from its C seed (about 20 s)
sh v5/tern prog.tn < input.txt   # compile (cached) and run
```
A word-frequency program in Tern (50 tokens; the same program in idiomatic Python is 66):
```
words = IN.lower().findall(r'[a-z]+')
for w, c in words.tally.items().sort(key=p => (-p[1], p[0])): print(w, c)
```
`IN` is all of stdin, `x.f` is a dot call that needs no parentheses, `tally` counts items, `p => ...` is a lambda. Plain Python also works as written. To teach a model Tern, put `v5/SPEC.md` in its context.

## Results
One strong model wrote solutions to held-out problem sets in both Tern and Python. Tokens are counted with the legacy Claude BPE tokenizer, comments and blank lines removed. "Break-even" is how many problems one context must hold before the shorter solutions pay for the spec's tokens. Raw data: `eval/<run>/metrics.md`, `metrics.json`, `FEEDBACK.md`.

| run | problems | first try (Tern / Python) | tokens Tern / Python | ratio | spec tokens | break-even |
|---|---|---|---|---|---|---|
| v0-run1 (bench) | 25 | 25 / 25 | 3,747 / 4,321 | 0.87 | 2,303 | 100 |
| v1-run1 (bench) | 25 | 24 / 25 | 3,359 / 4,160 | 0.81 | 1,490 | 47 |
| v1-run1 (bench2) | 15 | 14 / 14 | 2,595 / 2,953 | 0.88 | 1,490 | 62 |
| v2-run1-b2 | 15 | 15 / 15 | 2,631 / 2,961 | 0.89 | 1,520 | 69 |
| v2-run1-b3 | 10 | 10 / 10 | 4,933 / 4,916 | 1.00 | 1,520 | n/a |
| v3-run1-b3 | 10 | 10 / 10 | 4,141 / 4,759 | 0.87 | 1,807 | 29 |
| v3-run1-b4 | 10 | 9 / 9 | 5,708 / 6,893 | 0.83 | 1,807 | 15 |
| v4-run1-b4 | 10 | 9 / 9 | 5,614 / 6,572 | 0.85 | 1,692 | 18 |
| v4-run1-b5 | 10 | 10 / 10 | 8,917 / 11,561 | 0.77 | 1,692 | 6 |
| v5-run1-b4 | 10 | 9 / 9 | 6,791 / 6,572 | 1.03 | 1,781 | n/a |
| v5-run1-b5 | 10 | 10 / 10 | 11,378 / 11,561 | 0.98 | 1,781 | 97 |

What this shows so far:
- First-try accuracy has been equal in every run. With one strong model and Python-level semantics in both languages, the sets did not separate them (`CHANGES.md` discusses how to measure a real accuracy difference).
- Tern was shorter in 9 of 11 runs, by up to 23%. v5 moved closer to plain Python (classes, dataclasses, `Fraction`, f-strings only), and the v5 evaluator wrote mostly Python, so v5 solutions are about as long as Python ones.
- The research behind v4 (`research/`) found that surface syntax is already near the token floor under a real BPE tokenizer: 1-space indentation, shorter keywords and an implicit `it` lambda each saved under 1%. The levers that matter are first-try accuracy, spec size and library coverage.

## FAQ
**Why not just use Python?** Tern mostly is Python, and that is deliberate: a model writes the code it already "thinks in". Tern adds short forms that save tokens where the model is sure, removes Python limits that trip models (recursion limit, int-to-str digit limit), and compiles to native code.

**Is Tern meant for humans?** No. It is optimised for how fast, cheaply and correctly an LLM writes it. Humans are welcome to read it, but readability is not a goal.

**How fast is it?** In the v5 bench5 run, compiled Tern was faster than CPython on 9 of 10 problems. The total (1.98 s against 1.64 s, slowest test per problem) was dominated by one problem where the two solutions used different algorithms. See `eval/v5-run1-b5/FEEDBACK.md` and `CHANGES.md`.

**What is missing from Python?** `with`, `async`, `match`, `*args`/`**kw` parameters, `decimal`, and iterator objects (`__next__`, `iter()`). Generators run eagerly and return a list.

**How do I give Tern to a model?** Paste `v5/SPEC.md` into the prompt or system prompt and ask for Tern. `EVAL_PROTOCOL.md` describes exactly how the evaluation runs were done.

**Can I use it in my own experiments?** Yes, under the MIT license. If you publish results, `CITATION.cff` has citation details.

## Repository layout
- `vN/SPEC.md` — the language reference for version N (self-contained; what a model learns Tern from). Latest: `v5/`
- `v2/tern` … `v5/tern` — runners (v2–v4 run with `TERN_COMPAT=4`, the old string-interpolation rule) (native compiler in `compiler/`); `v0/`, `v1/` `tern.py` — the old Python interpreters, kept as references
- `CHANGES.md` — what changed between versions and why
- `bench/problems/<key>/` — v0 set: 25 tasks (easy 01–08, medium 09–16, hard 17–25), `problem.md` + `tests/`
- `bench2/problems/<key>/` — held-out set: 15 harder tasks
- `bench3/problems/<key>/` — held-out set: 10 tasks where the language itself is a risk (escaping, braces, parsing without exceptions, dates, wrapping arithmetic, big formatted output)
- `bench4/problems/<key>/` — held-out set: 10 long, rule-heavy tasks with edge cases and large inputs (money, calculator, justification, rooms, fuel, cache, diff, VM, exact linear algebra, config files)
- `bench5/problems/<key>/` — held-out set: 10 stateful simulations, a mini interpreter, parsers, decimal arithmetic, date recurrence
- `research/` — token-attribution and notation-rewrite measurements behind v4
- `tools/runtests.py` — run a directory of solutions against the tests
- `tools/metrics.py` — token counts (legacy Claude BPE tokenizer, `tools/tok.py`), pass rates, attempts
- `EVAL_PROTOCOL.md` — how an evaluator runs a measurement
- `eval/<run>/` — measurement runs
- `private/` — reference solutions and test generators; kept out of the public repo so the benchmarks stay uncontaminated

Run a program
```
sh compiler/build.sh                   # once per machine: builds the compiler from its C seed (~20 s, needs gcc, libgc, libgmp, libpcre2)
sh v5/tern prog.tn < input.txt         # compile (cached) and run
python3 v1/tern.py prog.tn < input.txt # the old v1 interpreter
```
Run tests
```
python3 tools/runtests.py [--set bench|bench2|bench3|bench4|bench5] --lang tern --dir SOLDIR [keys...]   # uses the newest version's runner
python3 tools/runtests.py [--set bench|bench2|bench3|bench4|bench5] --lang py   --dir SOLDIR [keys...]
```
Token counter: `python3 tools/tok.py file...` (needs `tokenizers` 0.21.4: `pip install tokenizers==0.21.4`, or put it in `tools/vendor/`).

## Native compiler
A C-runtime compiler written in Tern. It builds itself from a C seed with gcc alone and reproduces itself exactly. See `compiler/README.md`.

## Contributing
Anyone is welcome to join in. Useful contributions include:
- issues: bugs in the compiler or runtime, unclear spots in `v5/SPEC.md`, programs that should work but don't
- pull requests: fixes, faster runtime code, better error messages, more tests
- new benchmark problems (a `problem.md` plus `tests/NN.in` / `tests/NN.out`)
- language ideas: what would make Tern easier for a model to write correctly the first time

See `CONTRIBUTING.md` for how to get started.

## Support
If Tern is useful to you, you can support the work through [GitHub Sponsors](https://github.com/sponsors/yuchanahn). Crypto donations are also accepted.

- Crypto (EVM: Ethereum, Polygon, Arbitrum, Base, BNB Chain): `0x2988Fbf745164e5b805AfF37d7aeF22c711409Ca`

## License
MIT. See `LICENSE`.
