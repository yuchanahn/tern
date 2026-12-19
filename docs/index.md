---
layout: default
title: "Tern: a programming language for LLMs and AI coding agents"
description: "Tern is a programming language designed to be written by large language models: Python 3 compiled directly to a static x86-64 Linux ELF by a self-hosted compiler and pure-Tern runtime, with short forms that save tokens and open benchmarks against Python."
---

# Tern: a programming language for LLMs and AI coding agents

Tern is a programming language designed to be written by large language models (LLMs) and AI coding agents, not by people. It is Python 3 compiled directly to a static x86-64 Linux ELF, plus a few short forms that save output tokens. Its compiler and its runtime are both written in Tern, and the compiler is self-hosting.

The question behind it: if no human ever reads the code, what language lets a model write a correct program fastest, cheapest and right on the first try? Every version of Tern was changed only in response to measured evaluation results, and all of the data is public in the repository.

## Highlights
- Tern solutions were 2% to 23% shorter than the same model's Python in 9 of 11 evaluation runs.
- 104 of 105 Python solutions written by evaluators run unchanged as Tern.
- Native static ELFs from a pure-Tern runtime (mark-and-sweep GC, Lehmer big integers, regex engine, math, datetime, direct Linux syscalls); no recursion limit, no int-digit limit.
- The compiler bootstraps from the prebuilt native binary seed `compiler/seed/tnc`, then verifies itself: tnc2 is byte-identical to tnc3.
- The whole language reference fits in about 1,800 tokens, small enough for a system prompt.

## Example
```
words = IN.lower().findall(r'[a-z]+')
for w, c in words.tally.items().sort(key=p => (-p[1], p[0])): print(w, c)
```
A word-frequency count in 50 tokens; the same program in idiomatic Python is 66.

## Get started
```
git clone https://github.com/yuchanahn/tern && cd tern
sh compiler/build.sh
sh v5/tern prog.tn < input.txt
```
Nothing else is needed: no C compiler, assembler, linker or system library.

## Learn more
- [Language reference (v5)](https://github.com/yuchanahn/tern/blob/HEAD/v5/SPEC.md)
- [What changed in each version and why](https://github.com/yuchanahn/tern/blob/HEAD/CHANGES.md)
- [How the evaluations are run](https://github.com/yuchanahn/tern/blob/HEAD/EVAL_PROTOCOL.md)
- [Results table and FAQ](https://github.com/yuchanahn/tern#results)
- [Contributing](https://github.com/yuchanahn/tern/blob/HEAD/CONTRIBUTING.md)

Tern is MIT licensed. Contributions are welcome: issues, pull requests, new benchmark problems and language ideas.
