English | [한국어](README.ko.md)

# Tern: an environment for LLMs and AI coding agents to write software in

**Tern asks what software development looks like when the one writing, reading and maintaining the code is a large language model (LLM), not a person.**

Phase 1 built and measured a programming language for LLMs. Its main finding was negative: surface syntax barely matters. Phase 2 moves to what the data points at instead, the structure around the code: how a codebase is laid out, built and given its dependencies.

| phase | question | status |
|---|---|---|
| 1. Language | Can a language designed for LLMs make them write correct code with fewer tokens? | done: a self-hosting compiler, 11 evaluation runs, results below |
| 2. Codebase | Can a codebase organized for LLMs instead of humans make agents faster, cheaper and more often right? | started: this project now lives in one database (below); hypotheses and measurement design below |

## This repository is one database
There are no source folders here. The whole project (compiler, runtime, specs, benchmarks, evaluation runs, tools, and its full history) is one database file, `tern.db`, in Tern's own format. Agents work on it through `ti`, a tool written in Tern (`bin/ti` is its Linux x86-64 build, `bin/ti.exe` its Windows x64 build); files and folders exist only as views exported from it. Git is kept only to carry the database between machines and to host this page, the license and sponsorship.

- An **item** is the unit of code: one top-level definition with its comments (Tern and Python are split this way), or one whole file for everything else. Items have names, tags, computed dependencies and their own history.
- **Versions** live in the database: `ti commit`, `ti log`, `ti diff`, `ti checkout`. The git history before the switch was imported, all six commits.
- **Views**: `ti export -o DIR` writes the files for a build; `ti pack NAME` gives an agent one item and everything it depends on (for the compiler's median function, 5.6% of the program); `ti publish .` writes the few files git carries.
- Contents are content-addressed (SHA-256) and deflate-compressed, both implemented in Tern: 97.6 MB of files and history in a 36 MB database. Every exported file is byte-identical to what git held.

```
bin/ti files                       # what is in the project
bin/ti show compiler/front.tn:lex  # one item
bin/ti pack p_if                   # an item and what it depends on
bin/ti log                         # history
bin/ti export -o tree              # files, for building or reading
```
Design notes and open questions: `bin/ti show items/DESIGN.md`.

## Why phase 2
- **Phase 1 optimized the small term.** It cut output tokens (the code the model writes). In agentic coding, input tokens (reading files, searching, exploring, build logs) usually outnumber output tokens many times over. Folder layout, build tooling and dependency management decide that larger term.
- **Syntax is at its floor.** Under a real BPE tokenizer, shorter keywords, 1-space indentation and implicit lambdas each saved under 1% (`research/`). First-try accuracy was equal to Python in every run.
- **A new surface fights the training data.** Each version of the language drifted back toward plain Python, because that is what models already write. A phase 2 design must work with familiar views, not against them.

## Human code organization comes from human limits

| what people do | the human reason | what is different for an LLM |
|---|---|---|
| a folder tree | spatial memory to find things | it cannot see the tree; every look costs a tool call |
| keep the layout stable | people memorize where things are | it remembers nothing; every session starts fresh |
| split `src/`, `tests/`, `docs/` | different people and tools per artifact | understanding one thing means reading three places |
| DRY, layers of abstraction | fewer places for a person to change | every indirection is more reading |
| packages, semver ranges | coordination between teams | there is no one to coordinate with |
| build configuration files | write once, reuse | config DSLs are where models hallucinate most |
| the file as the unit | text editors and compile units | edits are string replacements, which fail when text repeats |

The central difference: a human codebase must stay stable because people memorize it. An agent memorizes nothing, so structure can be recomputed for each task.

## Phase 2 hypotheses
Structure
- **S1. Group by what changes together**, computed from history, instead of by concept (`models/`, `controllers/`). Target: one change touches one unit.
- **S2. Group by fact, not artifact type**: code, tests, contract and rationale for one thing live in one unit.
- **S3. The repository map is a build artifact**: symbol graph, call graph, invariants and entry points, generated on every build; a stale map fails the build. Agents read the map before exploring (a hand-written CLAUDE.md is the primitive version).
- **S4. Minimize the context closure**: the code needed to change one function safely (its dependencies and callers) is a design metric. Copy a helper rather than share it when sharing grows the closure.

Build
- **B1. Zero configuration**: the build graph is inferred from the code, one canonical way, nothing to hallucinate.
- **B2. Hermetic, content-addressed builds**: every artifact is a pure function of input hashes; failures are always local.
- **B3. Diagnostics as data**: a failing build emits values, paths, minimal counterexamples and the definitions involved, not one line for a person.
- **B4. Edits address definitions, not text**: stable IDs per definition and a single canonical format, so an edit is never ambiguous.

Dependencies
- **D1. A dependency is a copy of source with provenance**: vendored per function and pinned by hash; no version resolution, no diamond conflicts; the agent re-syncs patches.
- **D2. Depend on contracts, not names**: "a sort that passes these property tests" instead of `pkg@1.2`; a hallucinated package name cannot exist.
- **D3. Zero runtime dependencies by default**: everything needed is pulled in at build time.

Further out
- **R1. Code is a cache, the spec is the source**: intent, contracts and tests are versioned; the implementation is regenerated from them when the model improves.

Risks, from phase 1
- Models learned from millions of conventional repositories; an unfamiliar layout may cost what unfamiliar syntax cost. Mitigation: store in whatever form measures best, but show the agent familiar files.
- People still review code, so a human-readable view stays.
- Names carry meaning for models. Descriptive names stay, whatever the storage.

## How phase 2 will be measured
Same discipline as phase 1: change only in response to measured results, keep every run in the repository.
- metrics: input tokens read before the first correct edit, tool calls per task, context closure size, failures caused by build or dependencies, edits that failed as ambiguous
- design: one mid-size repository in several variants (conventional; grouped by co-change; grouped by fact; conventional plus a generated map), the same agent, the same 20-40 change tasks, separate sessions per variant
- first steps: the measurement harness and S3 (generated map), then B1 (zero-config build); they need no change the training data has not seen

## Phase 1 results: the language
Tern the language is Python 3 plus a few short forms that save tokens, compiled directly to x86-64 executables for Linux (static ELF) and Windows (PE32+). The compiler and the runtime are both pure Tern: `compiler/front.tn`, `x64.tn`, `gen.tn` and `tnc.tn` cover the front end, the x86-64 encoder and the code generator, and `compiler/rt_*.tn` is the runtime. No C compiler, assembler or linker is involved at any stage.

- **Token-efficient, slightly:** Tern solutions were 2% to 23% shorter than the same model's Python in 9 of 11 runs; v5, closest to Python, was about even.
- **Python-compatible:** 104 of 105 Python solutions written by evaluators run unchanged as Tern.
- **Native and fast:** linked straight from the pure-Tern runtime (mark-and-sweep GC, Lehmer big integers, regex engine, math, datetime, direct Linux syscalls or kernel32 calls) into one x86-64 executable; no recursion limit, no int-digit limit.
- **Self-hosting compiler:** `compiler/front.tn` + `x64.tn` + `gen.tn` + `tnc.tn` compile themselves and reach a fixed point on Linux and on Windows; tnc2 is byte-identical to tnc3, and each OS's compiler can be cross-built on the other byte for byte.
- **Spec small enough for a prompt:** the whole v5 language reference (`v5/SPEC.md`) is about 1,800 tokens.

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

What this showed:
- First-try accuracy was equal in every run. With one strong model and Python-level semantics in both languages, the sets did not separate them (`CHANGES.md` discusses how a real accuracy difference could be measured).
- Tern was shorter in 9 of 11 runs, by up to 23%, but v5 moved toward plain Python and its solutions are about as long as Python's. The spec's tokens rarely pay for themselves.
- Surface syntax is already near the token floor (`research/`). The language is not where the leverage is, which is why phase 2 exists.

## Quick start (the phase 1 language)
Needs Linux x86-64 or Windows x64 and nothing else; there is no C compiler, assembler, linker, shell or system library to install.
```
git clone https://github.com/yuchanahn/tern && cd tern
bin/ti export -o tree && cd tree                   # the project's files, from tern.db (bin\ti.exe on Windows)
compiler/seed/tnc-linux-x64 --bootstrap compiler   # builds the compiler from its seed and checks tnc2 == tnc3
~/.tern-build/tern prog.tn < input.txt             # compile (cached) and run
```
On Windows the seed is `compiler\seed\tnc-windows-x64.exe` and the driver `%USERPROFILE%\.tern-build\tern.exe`.
A word-frequency program in Tern (50 tokens; the same program in idiomatic Python is 66):
```
words = IN.lower().findall(r'[a-z]+')
for w, c in words.tally.items().sort(key=p => (-p[1], p[0])): print(w, c)
```
`IN` is all of stdin, `x.f` is a dot call that needs no parentheses, `tally` counts items, `p => ...` is a lambda. Plain Python also works as written. To teach a model Tern, put `v5/SPEC.md` in its context.

## FAQ
**Why not just use Python?** For writing code, phase 1 says Python is about as good. That is the reason for phase 2: the gains left are in how a codebase is stored, built and depended on, not in the language. Tern's compiler stays useful as a native, limit-free runtime for Python-style code written by models.

**Is Tern meant for humans?** No. It is optimized for how fast, cheaply and correctly an LLM works. Humans are welcome to read it, but human convenience is not a goal; a human-readable view is kept only for review.

**How fast is the compiled language?** In the v5 bench5 run, compiled Tern was faster than CPython on 9 of 10 problems. The total (1.98 s against 1.64 s, slowest test per problem) was dominated by one problem where the two solutions used different algorithms. See `eval/v5-run1-b5/FEEDBACK.md` and `CHANGES.md`.

**What is missing from Python?** `with`, `async`, `match`, `*args`/`**kw` parameters, `decimal`, and iterator objects (`__next__`, `iter()`). Generators run eagerly and return a list.

**Can I use it in my own experiments?** Yes, under the MIT license. If you publish results, `CITATION.cff` has citation details.

## Project layout (paths inside tern.db)
Paths are names the export uses, not a place where code is kept.
- `vN/SPEC.md` — the language reference for version N (self-contained; what a model learns Tern from). Latest: `v5/`
- `v2/tern` … `v5/tern` — runners (v2–v4 run with `TERN_COMPAT=4`, the old string-interpolation rule) (native compiler in `compiler/`); the v0/v1 interpreters are retired (in the history: `bin/ti log`)
- `compiler/` — the self-hosting native compiler (`front.tn`, `x64.tn`, `gen.tn`, `tnc.tn`) and the pure-Tern runtime (`rt_*.tn`); see `compiler/README.md`
- `items/` — `ti.tn` (the database tool, written in Tern; built as `bin/ti` and `bin/ti.exe`) and `DESIGN.md`
- `CHANGES.md` — what changed between versions and why
- `bench/` … `bench5/` `problems/<key>/` — problem sets (`problem.md` + `tests/`): 25 base tasks, then held-out sets of 15 harder tasks, 10 where the language itself is a risk, 10 long rule-heavy tasks, 10 stateful simulations and parsers
- `research/` — token-attribution and notation-rewrite measurements behind v4
- `tools/runtests.tn` — run a directory of solutions against the tests
- `tools/metrics.tn` — token counts (legacy Claude BPE tokenizer, `tools/tok.tn`), pass rates, attempts
- Every tool is a Tern program; there is no Python in the project
- `EVAL_PROTOCOL.md` — how an evaluator runs a measurement
- `eval/<run>/` — measurement runs
- `private/` — reference solutions and test generators; kept out of the public repo so the benchmarks stay uncontaminated

Run tests
```
sh v5/tern tools/runtests.tn [--set bench|bench2|bench3|bench4|bench5] --lang tern --dir SOLDIR [keys...]   # uses the newest version's runner
sh v5/tern tools/runtests.tn [--set bench|bench2|bench3|bench4|bench5] --lang py   --dir SOLDIR [keys...]   # the Python baseline, run with python3
```
Token counter: `sh v5/tern tools/tok.tn file...` (BPE written in Tern; same counts as the `tokenizers` library).

## Contributing
Anyone is welcome to join in. Useful contributions include:
- phase 2: evidence on where agents spend their tokens, repositories and change tasks to measure on, prototypes of the hypotheses above
- changes to the project: there are no source files to send a pull request against; open an issue with the change (a `ti diff` is ideal)
- issues: bugs in the compiler or runtime, unclear spots in `v5/SPEC.md`, programs that should work but don't
- pull requests: fixes, faster runtime code, better error messages, more tests
- new benchmark problems (a `problem.md` plus `tests/NN.in` / `tests/NN.out`)

See `CONTRIBUTING.md` for how to get started.

## Support
If Tern is useful to you, you can support the work through [GitHub Sponsors](https://github.com/sponsors/yuchanahn). Crypto donations are also accepted.

- Crypto (EVM: Ethereum, Polygon, Arbitrum, Base, BNB Chain): `0x2988Fbf745164e5b805AfF37d7aeF22c711409Ca`

## License
MIT. See `LICENSE`.
