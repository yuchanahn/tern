---
layout: default
title: "Tern: a programming language for LLMs and AI coding agents"
description: "Tern is a programming language designed to be written by large language models: Python 3 compiled to native code through C, with short forms that save tokens, a self-hosting compiler and open benchmarks against Python."
---

# Tern: a programming language for LLMs and AI coding agents

Tern is a programming language designed to be written by large language models (LLMs) and AI coding agents, not by people. It is Python 3 compiled to native code through C, plus a few short forms that save output tokens. Its compiler is written in Tern and is self-hosting.

The question behind it: if no human ever reads the code, what language lets a model write a correct program fastest, cheapest and right on the first try? Every version of Tern was changed only in response to measured evaluation results, and all of the data is public in the repository.

## Highlights
- Tern solutions were 2% to 23% shorter than the same model's Python in 9 of 11 evaluation runs.
- 104 of 105 Python solutions written by evaluators run unchanged as Tern.
- Native code with a Boehm GC runtime and GMP big integers; no recursion limit, no int-digit limit.
- The compiler builds from a C seed with gcc alone and reproduces itself exactly.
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
Needs gcc, libgc-dev, libgmp-dev and libpcre2-dev.

## Learn more
- [Language reference (v5)](https://github.com/yuchanahn/tern/blob/HEAD/v5/SPEC.md)
- [What changed in each version and why](https://github.com/yuchanahn/tern/blob/HEAD/CHANGES.md)
- [How the evaluations are run](https://github.com/yuchanahn/tern/blob/HEAD/EVAL_PROTOCOL.md)
- [Results table and FAQ](https://github.com/yuchanahn/tern#results)
- [Contributing](https://github.com/yuchanahn/tern/blob/HEAD/CONTRIBUTING.md)

Tern is MIT licensed. Contributions are welcome: issues, pull requests, new benchmark problems and language ideas.
