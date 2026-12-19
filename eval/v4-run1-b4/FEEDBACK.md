# FEEDBACK — v4-run1-b4 (bench4, Tern v4 vs Python)

Result: first try Tern 9/10, Python 9/10; final both 10/10 (Tern k10 at attempt 4, Python k10 at attempt 2).
Tokens (final) Tern 5,614 vs Python 6,572 (0.85). Tern + spec (1,692) = 7,306; break-even 17.7 problems per context.
Warm runtime Tern 1.64 s vs Python 2.10 s.
Compared with v3 on this set (Tern 9/10, Python 9/10, 5,708 vs 6,893 tokens, spec 1,807, 1.28 s vs 1.74 s): same pass
rate, Tern slightly shorter, Python also shorter in this run, so the gap is smaller (0.85 vs 0.83); the spec is 115 tokens
smaller, but break-even got worse (17.7 vs about 15.2) because the per-problem saving shrank.

## What was hard or ambiguous in the spec
- `"..."` interpolates and `'...'` never does: "a literal `{name` is `\{name` or `'...'`, which never interpolates".
  This is stated, but it bit me in k10: I wrote `fail('error: missing {rs}.{rk}')` in single quotes out of Python habit
  (attempt 2 failure). The rule is easy to read and easy to forget while writing; Python habit says quote style does
  not matter.
- Interpolation with `?:` inside braces (`"{b < 0 ? '-' : ''}"`): the spec says `{expr:spec}`, so a `:` inside the
  expression might be taken as the format spec. I moved it out before running (pre-run edit, k01). A sentence on this
  would help.
- `import` requirement: the spec lists modules "import as in Python", but the builtin string regex functions
  (`s.findall`, `s.match`, `s.search`, `s.sub`) need no import, so in k10 I mixed `re.finditer` (needs import) with the
  builtins and forgot the import (attempt 1 compile error). There is no builtin `finditer`; I wanted match positions.
- `IN.lines` drops `\r` and the empty last line; good, but `s.words` splits on all whitespace. k03 needs spaces only
  (tabs are word characters), so I used `split(' ')`. The spec does not say what `.words` splits on.
- `heap(xs)` / `hpush` / `hpop` / `hpeek`: clear. `fill`, `grid`: clear.
- `catch(parse, m => m)` returning either a tuple or the message string forced an `isinstance(prog, str)` check in k08;
  a way to tell success from failure (or a documented sentinel) would be nicer.

## Python habits that leaked
- Single-quoted f-string-like text in k10 (above).
- `re.finditer` without import (above): in Python `re` is always imported first; in Tern most regex work is a builtin,
  so the import is easy to drop for the one function that is not.
- Everything else was Python-shaped Tern with short forms, and it worked.

## Wishes
- k10: a builtin `finditer` (or `s.findall` with positions) so all regex use is import-free.
- k09: rationals (no `fractions`), though fraction-free elimination was short enough here (380 vs 386 tokens).
- k06: an ordered dict with `move_to_end`/`popitem(last=False)` documented; I was unsure, so I wrote lazy-heap LRU
  with stamps instead. It worked, but cost tokens (391 vs 407, the smallest saving).

## Where Tern helped
- Short functions, `?:`, `.len`, `.words`, `.ints`, `fill`, `grid`, `heap`, `puts`, `IN.words` saved boilerplate in
  every problem; k07 (0.67) and k04 (0.78) shrank most.
- `fail`/`catch` for error lines in k02 and k08 was shorter than exception classes.
- Unlimited ints with no str-digit limit (k02 powers up to 10000).
- Runtime: k08 (VM, 0.09 s vs 0.28 s), k09, k10 faster in Tern.

## Where Tern hurt
- k10: three Tern-only failure causes in a row (missing import, quote style, then the same continuation misread as
  Python). Two of the three are language traps that Python does not have.
- k07 ran slower in Tern (0.31 s vs 0.21 s) on a plain 1500x1500 DP over lists of lists; k06 about equal.

## Confidence (1–5) before running
- Tern: 3. Actual: 9/10 first try.
- Python: 4. Actual: 9/10 first try.

## Protocol problems
- Same as in b5: one session writes both languages, so the second language benefits from the first's thinking, and the
  spec-misread in k10 was shared. I fixed Tern only from runner feedback, which cost two extra attempts for bugs I had
  partly seen while reviewing; the protocol could say whether self-review before a rerun is allowed.
- Pre-run edits (k01, k02 in Tern) are allowed and logged, but they hide trap hits from the first-try number.
