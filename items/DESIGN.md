# Code as items: design notes

Status 2026-12-19: first prototype (`ti.py`). The design is meant to grow by measurement, like phase 1.

## Idea
The unit of code is an item in a database, not a file. Folders and files exist only as views computed for the
reader: the whole program for the compiler, a context pack for an agent changing one item, a text export for a
human reviewer. The human reasons for files and folder trees (spatial memory, a stable layout, editors) do not
apply to an agent, which reads through tool calls anyway and remembers nothing between sessions.

## Prototype (ti.py)
- Store: one SQLite file. Tables `items` (name, kind, order key, text, trailing blank lines, hash), `tags`,
  `deps` (computed), `history` (every version of every item), `meta` (line ending of the imported file).
- Item = one top-level definition with its leading comment lines: `f(a) =` short functions, `def`, `class`,
  constants, or a loose statement. Names are the identity; a repeated name gets `name#2`.
- Section header comments (`# ---- lexer`) become tags of the items after them, not a place in a tree.
- Order is a real-valued key, so an item is inserted between two others without renumbering.
- Dependencies: identifiers in an item's code (strings and comments removed) that name other items.
  This over-approximates (a local variable named like an item counts) but never misses a top-level use.
- Edits address names: `put NAME` replaces one item; no string matching, so no ambiguous edits.
- `pack NAME`: the item plus everything it depends on, transitively, in program order; `-c` adds direct callers.

## First check: compiler/ternc.tn (2,189 lines)
- 155 items (114 functions, 39 constants); `import` then `export` reproduces the file byte for byte (CRLF and LF).
- Whole program 29,905 tokens. Median pack for a function 1,681 tokens (5.6% of the program); with direct callers
  6,384. The largest pack is `compile_program` (29,575), which reaches almost everything, as expected.
- So for a typical function, an agent needs about a twentieth of the file to see everything that function can
  reach. Whether that makes its edits faster or more often right is the next measurement, not a result yet.

## Open questions
1. Version control: the SQLite file is not diffable. Options: a text dump per item committed to git, an
   append-only log of item versions as the source of truth, or the database itself plus `export` for review.
2. Granularity: top-level only for now. Classes are one item; methods may need to be items of their own.
3. Dependency accuracy: names only. The compiler's own scope analysis could give exact edges.
4. Build from items: the compiler reads the export today. Compiling per item (content-addressed) is later work.
5. Agent interface: a CLI now. An MCP server with the same commands would let agents use it directly.

## Next steps
1. A measurement harness: the same change tasks on `ternc.tn` given as one file versus through `ti`, comparing
   input tokens, tool calls and correctness.
2. Exact dependencies from `ternc`'s scope analysis.
3. Decide the version control story (question 1) before any real code lives only in a database.
