# Native compiler and self-hosting plan

> Status 2026-12-17: done as planned and self-hosting. Results, gaps and next steps are in compiler/README.md.

What exists now: stage 0 = Tern implemented in Python (`vN/tern.py`: lexer → parser → AST → Python source → exec).

## Key decision
Self-hosting does not need a separate compiler written by hand in C first. The Python-hosted implementation can be
stage 0 (as Rust bootstrapped from OCaml and Go from C). What must be written in C is the **runtime**, because
compiled Tern code needs Python-like values at run time. Plan:

1. **Freeze Tern-core** — the subset a compiler needs: functions, if/while/for, lists, dicts, strings, ints, tuples,
   recursion, f-string interpolation. No lambdas/closures/generators at first.
2. **C runtime `trt.c`** (~4–6k lines): tagged values (small int / bigint / float / str / list / tuple / dict / set /
   function), mark-sweep GC, insertion-ordered hash dict, bigint (base 10^9 limbs; needed for h02/h10-style problems),
   str methods used by the compiler, print/str formatting identical to the Python-hosted version, float repr
   (shortest round-trip, e.g. a Ryu port), heap/deque builtins.
3. **Compiler in Tern `ternc.tn`** (~1.5–2k lines): lexer + parser (port of tern.py) + code generator emitting C that
   calls the runtime. Unlimited recursion: compile Tern calls on a heap-allocated frame stack or give the main thread a
   large stack.
4. **Bootstrap**: run `ternc.tn` on stage 0 (Python) to compile `ternc.tn` → `ternc1.c` → gcc → `ternc1`.
   `ternc1` compiles `ternc.tn` → `ternc2.c`; build `ternc2`; `ternc2` compiles again → `ternc3.c`.
   Fixed point: `ternc2.c == ternc3.c` byte-for-byte.
5. **Conformance**: all 40 benchmark problems (bench + bench2) and their tests, plus differential testing of native
   vs Python-hosted output on random programs/inputs.
6. Then widen Tern-core back to full Tern (lambdas/closures, comprehensions, memo, format specs).

## Hard parts (where effort goes)
- Matching Python semantics exactly: integer division/modulo signs, slicing, bigints, float formatting, dict order,
  string methods. Any mismatch silently changes program output.
- GC + closures + unlimited recursion together.
- Error messages with Tern line numbers in native code (needs a line table).

## How this relates to the experiment
The measured metrics (output tokens, accuracy, fix rounds) depend on the language surface and spec, not on the
implementation. A native compiler changes run speed only. So the compiler is engineering work for later, and the
language should first settle through a few more evaluation rounds; otherwise the C runtime gets rewritten each round.
