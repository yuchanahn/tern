---
layout: default
title: "Tern: an environment for LLMs and AI coding agents to write software in"
description: "Tern asks what software development looks like when an LLM writes, reads and maintains the code: a codebase stored as one database of items, with a self-hosting native toolchain written in its own language."
---

# Tern: an environment for LLMs and AI coding agents to write software in

Tern asks what software development looks like when the one writing, reading and maintaining the code is a large language model, not a person.

## Phase 1: the language (closed)
A programming language designed for LLMs, measured against Python over 11 runs. First-try accuracy was equal every time, and the token saving disappeared as the language converged on the Python models already write. Surface syntax is at its token floor. What remains is the project's own toolchain: a self-hosting compiler and runtime written entirely in Tern, emitting x86-64 executables for Linux and Windows with no C, libc, assembler or linker.

## Phase 2: the codebase
In agentic coding, reading costs far more than writing. Phase 2 works on what decides reading: how a codebase is stored, built and given its dependencies. The project itself is the first subject:

- The whole project, with its history, is one database file, `tern.db`. Folders and files are views computed for a reader.
- The unit of code is an item: one top-level definition with its comments, with a name, tags, computed dependencies and its own history.
- Agents read an item with exactly what it depends on (`ti pack`), edit by name instead of by text, and version items in the database. Git only carries the database between machines.

## Learn more
- [README: hypotheses, how phase 2 is measured, quick start](https://github.com/yuchanahn/tern#readme)
- [Contributing](https://github.com/yuchanahn/tern#contributing)

Tern is MIT licensed. Contributions are welcome, above all evidence on where agents spend their tokens.
