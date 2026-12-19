English | [한국어](README.ko.md)

# Tern: an environment for LLMs and AI coding agents to write software in

**Tern asks what software development looks like when the one writing, reading and maintaining the code is a large language model (LLM), not a person.**

Phase 1 built and measured a programming language for LLMs. Its main finding was negative: surface syntax barely matters. Phase 2 moves to what the data points at instead, the structure around the code: how a codebase is laid out, built and given its dependencies.

| phase | question | status |
|---|---|---|
| 1. Language | Can a language designed for LLMs make them write correct code with fewer tokens? | closed: no; summary in `PHASE1.md` |
| 2. Codebase | Can a codebase organized for LLMs instead of humans make agents faster, cheaper and more often right? | started: this project lives in one database with branches, item-level merges and builds from items (below) |

## This repository is one database
There are no source folders here. The whole project (compiler, runtime, language reference, tools, and its full history) is one database file, `tern.db`, in Tern's own format. Git carries it in 4 MB pieces (`db/`): the file only grows at its end, so a push adds what was appended, and `ti` puts the pieces back together on first use after a clone or pull. One machine writes the pieces; work from anywhere else (a cloud session, another computer) comes back as a bundle, never as a second copy of the file. `ti serve` is for agents on the same machine or network; this project does not expose it to the internet. Agents work on it through `ti`, a tool written in Tern (`bin/ti` is its Linux x86-64 build, `bin/ti.exe` its Windows x64 build); files and folders exist only as views exported from it. Git is kept only to carry the database between machines and to host this page, the license and sponsorship.

- An **item** is the unit of code: one top-level definition with its comments (Tern and Python are split this way), or one whole file for everything else. Items have names, tags, computed dependencies and their own history.
- **Versions** live in the database: `ti commit`, `ti log`, `ti diff`, `ti checkout`. The git history before the switch was imported, all six commits.
- **Branches copy nothing.** A branch is a few refs; it costs only the items it changes, so parallel agents need no worktrees or folder copies. Each command names its branch (`-b NAME`), so agents on different branches never touch each other's state, and two writers on one branch are refused rather than silently merged.
- **Merges are item by item.** Different items never conflict, only the same item changed on both sides. A merge also reports items that use something the other side changed or removed, builds the affected programs and commits only if they build; compile errors point at `path:item:line`.
- **Builds read items, not folders.** `ti build` and `ti run` compile a program straight from a branch's items; `ti bootstrap` rebuilds the compiler from its seed item and checks its fixed point. Executables are cached by content.
- **Work travels as bundles, or stays on one server.** 	i -b NAME bundle FILE writes what the branch added since it left main (its commits, changed items and refs; usually a few KB) and `ti fetch FILE` checks every hash, refuses a damaged or incomplete bundle, appends and sets the branch, so `ti merge NAME` lands it as usual. `ti serve` gives the database to agents elsewhere: `ti -r HOST:PORT COMMAND` (or `TI_REMOTE`) runs any command there, `ti mcp` included, with a shared token (`TI_TOKEN`) and an encrypted channel (X25519, ChaCha20-Poly1305).
- **Agents use it as tools.** `ti mcp` serves the same commands over MCP (pack, show, put, commit, branch, merge, build, run, ...).
- **Views**: `ti export -o DIR` writes the files for a build; `ti pack NAME` gives an agent one item and everything it depends on (for the compiler's median function, 5.6% of the program); `ti publish .` writes the few files git carries.
- Contents are content-addressed (SHA-256) and deflate-compressed, both implemented in Tern: 97.6 MB of files and history in a 36 MB database. Every exported file is byte-identical to what git held.

```
bin/ti files                       # what is in the project
bin/ti show compiler/front.tn:lex  # one item
bin/ti pack p_if                   # an item and what it depends on
bin/ti log                         # history
bin/ti branch fix-x                 # a branch; then: bin/ti -b fix-x put REF < new.tn
bin/ti merge fix-x                  # into main, item by item
bin/ti run tok README.md            # build from items and run
bin/ti mcp                          # the same, as MCP tools for an agent
bin/ti -b fix-x bundle fix-x.tnb   # a branch as one file; elsewhere: bin/ti fetch fix-x.tnb
bin/ti serve                        # the database for agents on this machine or LAN: bin/ti -r HOST:7411 ...
```
Design notes and open questions: `bin/ti show items/DESIGN.md`.

## Why phase 2
- **Phase 1 optimized the small term.** It cut output tokens (the code the model writes). In agentic coding, input tokens (reading files, searching, exploring, build logs) usually outnumber output tokens many times over. Folder layout, build tooling and dependency management decide that larger term.
- **Syntax is at its floor.** Under a real BPE tokenizer, shorter keywords, 1-space indentation and implicit lambdas each saved under 1% (`PHASE1.md`). First-try accuracy was equal to Python in every run.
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
- No person reviews changes: this project starts from the hypothesis that collaboration styles and structures built for human readers are the bottleneck. So a change that builds but behaves wrongly has nothing to stop it. Mitigation: checks that agents run on merge (contracts, property tests) take the place of review.
- Names carry meaning for models. Descriptive names stay, whatever the storage.

## How phase 2 will be measured
Same discipline as phase 1: change only in response to measured results, and keep every run in the project.
- metrics: input tokens read before the first correct edit, tool calls per task, context closure size, failures caused by build or dependencies, edits that failed as ambiguous
- design: one mid-size repository in several variants (conventional; grouped by co-change; grouped by fact; conventional plus a generated map), the same agent, the same 20-40 change tasks, separate sessions per variant
- first steps: the measurement harness and S3 (generated map), then B1 (zero-config build); they need no change the training data has not seen

## Phase 1, in short
Over 11 measured runs, a language designed for LLMs matched Python's first-try accuracy every time, and its token saving (up to 23% early on) disappeared as it converged on the Python models already write. Surface syntax is at its token floor. The full results, the method and what was learned are on one page, `PHASE1.md`; the raw data is in the project history.

What phase 1 left behind is the project's own toolchain. Tern the language (`SPEC.md`, about 1,800 tokens) is Python 3 plus a few short forms, compiled directly to x86-64 executables for Linux (static ELF) and Windows (PE32+) by a self-hosting compiler. The compiler and its runtime (mark-and-sweep GC, big integers, regex engine, math, datetime, raw Linux syscalls or kernel32 calls) are pure Tern: no C, libc, assembler or linker at any stage. Each OS's compiler reaches a fixed point (tnc2 == tnc3) and cross-builds the other byte for byte. Every tool in this project, `ti` included, is written in it.

## Quick start
Needs Linux x86-64 or Windows x64 and nothing else; there is no C compiler, assembler, linker, shell or system library to install.
```
git clone https://github.com/yuchanahn/tern && cd tern
bin/ti bootstrap                                   # builds the toolchain from the items in tern.db and checks tnc2 == tnc3
~/.tern-build/tern prog.tn < input.txt             # compile (cached) and run
bin/ti new hello                                   # a new project: hello/tern.db with main.tn; in it, `ti run`
```
On Windows use `bin\ti.exe`; the driver is `%USERPROFILE%\.tern-build\tern.exe`. `bin/ti export -o DIR` writes the project's files if you want to read them as a folder.
A word-frequency program in Tern (50 tokens; the same program in idiomatic Python is 66):
```
words = IN.lower().findall(r'[a-z]+')
for w, c in words.tally.items().sort(key=p => (-p[1], p[0])): print(w, c)
```
`IN` is all of stdin, `x.f` is a dot call that needs no parentheses, `tally` counts items, `p => ...` is a lambda. Plain Python also works as written. To teach a model Tern, put `SPEC.md` in its context.
For DB-native CLI regression tests, run **ti check PROGRAM checks/suite.json**. It builds once and compares stdout, stderr and exit exactly (15-second timeout per case). Example suite:

    [{"args":["--short",{"file":"checks/input.txt"}],"expect":"checks/output.txt"}]

Optional **input** passes a fixture on stdin; **stderr** defaults to empty and **exit** to 0. Fixtures are exact files stored under **checks/**. File arguments are copied to temporary build storage and removed. Like **ti run**, this executes trusted project code with your normal access.
To add and update several files or items together, save this UTF-8 JSON as plan.json and run **ti batch --file plan.json**:

    {"ops":[{"write":"demo.tn","text":"a() = 1\nb() = 2\n"},{"put":"demo.tn:c","after":"demo.tn:a","text":"c() = 3\n"}]}

Without --file, batch reads UTF-8 JSON on stdin. All text is inline; no operation reads a host file or runs a command. Writes keep exact bytes; named puts retain the usual item trailing-newline convention. A failed operation does not publish the work tree. Keep ordinary single-writer coordination.

For multiline bodies without JSON quoting, use **ti batch --blocks --file plan.txt**:

    <<< write demo.tn
    a() = 1
    b() = 2
    >>>
    <<< put demo.tn:c after demo.tn:a
    c() = 3
    >>>

Headers start at column one and target paths in block headers cannot contain spaces. An exact **>>>** line closes a block; its own newline is not included. **>>>!** drops one trailing LF or CRLF from the body, useful for fixtures without a final newline. Prefix either sentinel with a backslash for a literal body line; on lines consisting of one or more backslashes followed by a sentinel, one backslash is removed. Other body bytes, including line endings, are preserved for write; put still applies its existing item newline convention. The default JSON form is unchanged.

## FAQ
**Why not just use Python?** For writing code, phase 1 says Python is about as good. That is the reason for phase 2: the gains left are in how a codebase is stored, built and depended on, not in the language. Tern's compiler stays useful as a native, limit-free runtime for Python-style code written by models.

**Is Tern meant for humans?** No. It is optimized for how fast, cheaply and correctly an LLM works. Humans are welcome to read it, but neither human convenience nor human review is a goal. The project starts from the hypothesis that structures built for human readers are the bottleneck.

**How fast is the compiled language?** In the last phase 1 run, compiled Tern was faster than CPython on 9 of 10 problems; the one exception used a different algorithm.

**What is missing from Python?** `with`, `async`, `match`, `*args`/`**kw` parameters, `decimal`, and iterator objects (`__next__`, `iter()`). Generators run eagerly and return a list.

**Can I use it in my own experiments?** Yes, under the MIT license. If you publish results, `CITATION.cff` has citation details.

## Project layout (paths inside tern.db)
Paths are names the export uses, not a place where code is kept.
- `SPEC.md` — the Tern language reference (self-contained; what a model learns Tern from)
- `compiler/` — the self-hosting native compiler (`front.tn`, `x64.tn`, `gen.tn`, `tnc.tn`), the pure-Tern runtime (`rt_*.tn`), the driver (`tern.tn`) and the seeds; see `compiler/README.md`
- `items/` — `ti.tn` (the database tool; built as `bin/ti` and `bin/ti.exe`) and `DESIGN.md`
- `tools/tok.tn` — token counter (the legacy Claude BPE tokenizer, written in Tern; same counts as the `tokenizers` library)
- `PHASE1.md` — phase 1 in one page

## Contributing
Anyone is welcome to join in. Useful contributions include:
- phase 2: evidence on where agents spend their tokens, repositories and change tasks to measure on, prototypes of the hypotheses above
- changes to the project: there are no source files to send a pull request against; open an issue with the change (a `ti diff` is ideal)
- issues: bugs in the compiler or runtime, unclear spots in `SPEC.md`, programs that should work but don't

See `CONTRIBUTING.md` for how to get started.

## Support
If Tern is useful to you, you can support the work through [GitHub Sponsors](https://github.com/sponsors/yuchanahn). Crypto donations are also accepted.

- Crypto (EVM: Ethereum, Polygon, Arbitrum, Base, BNB Chain): `0x2988Fbf745164e5b805AfF37d7aeF22c711409Ca`

## License
MIT. See `LICENSE`.
