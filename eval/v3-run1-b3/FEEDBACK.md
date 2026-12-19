# FEEDBACK — v3-run1-b3 (bench3, Tern v3 vs Python)

Result: both 10/10 on the first try. Tokens (final, no comments): Tern 4,141, Python 4,759 (Tern 13% smaller);
Tern + spec 5,948 (spec 1,807); break-even ~29 problems.
Compared with v2-run1-b3: Tern 4,933 vs Python 4,916 then (no saving), so v3 code is ~16% shorter on the same set; the
spec grew from 1,520 to 1,807 tokens.
Run time (slowest test each, summed): Tern 9.41 s, Python 0.58 s — almost all of it is one Tern program (below).

## The big one: `s.match(re, i)` is linear in the length of s
j05-template took 8.59 s on its 360 KB test (limit 10 s); Python 0.06 s. The loop scans the template once and calls
`t.match("[a-z_][a-z0-9_]*", i + 1)` at each `{` (~44k times). I measured after the run:
- the same loop calling `t[i + 1:i + 40].match(...)` instead: 0.29 s;
- `match` on a 3,000-char string 40,000 times at index 5: 0.23 s.
So each `match(re, i)` costs time proportional to the whole string (or the rest of it), not to the match. The spec
presents `s.match(re, i=0)` as the way to match "starting exactly at i", which is exactly what a hand-written scanner
does in a loop, so this is the idiom a model will reach for. Either make it O(match length) or say in the spec that it
copies/scans the string. With a slightly bigger test this would have been a timeout that no first try could foresee.

## What was hard or ambiguous in the spec
- `x ?? default` on a missing dict key. In j03 I first wrote `tot[a] = (tot[a] ?? 0) + n`, reading `??` as a "missing
  value" operator; it is a nil test only, and `tot[a]` raises as in Python. I caught it before running (logged as a pre-run
  edit) and used `dd(0)`. The spec is correct ("a ?? b is a unless a is nil") but the operator invites this mistake.
  A dict `d[k] ?? 0` pattern, or a one-line warning, would help.
- Escapes in single quotes: I relied on `'\\u{%x}' % o` (single quotes, so the `{` is not interpolated) also processing
  `\\`. It worked, but the spec does not say whether `'...'` processes escapes.
- Literal braces: `"\{\{"` and `"}}"` worked as I guessed from "other literal braces are `\{`". A note that `}` never
  needs escaping would remove the doubt.
- `"{c // 100:,}"` (thousands separator in an interpolation spec) worked; I wasn't sure the format mini-language was full Python.

## Python habits that leaked
- `??` with a dict lookup (above) — the only one.
- Everything else written as Python (`split(" ", 2)`, `rindex`, `find`, `%` formatting, `isinstance(v, dict)`, chained
  comparisons) worked.

## Where Tern helped
- j01: `json(IN)` with exact big ints, and no thread/recursion-limit/int-digit-limit boilerplate (Python needed
  `set_int_max_str_digits`, `setrecursionlimit`, a big-stack thread, and bytes/UTF-8 handling for output).
- j04/j09: `days(y, m, d)` / `ymd(n)` and `s.ints` on dates made date arithmetic short and exact.
- j07: nested functions with `fail`/`catch` for parse-while-evaluating; no `nonlocal`.
- j08/j06: `dd(0)`, `.join`, `.map` chains read cleanly.

## Where Tern hurt
- j05 run time (above).
- j09 was the one problem where Tern was longer than Python (532 vs 465 tokens): Python had `datetime` + a regex with
  groups to validate a timestamp; in Tern I wrote the field checks by hand. A full-match regex with groups returning the
  groups as a list (or nil) would have been shorter; `match` returning groups exists but can't anchor the end.

## Wishes
- j05: an O(1)-start `match(re, i)` (most important).
- j09/j10: `s.fullmatch(re)` (anchored both ends, groups as a list or nil).
- j03: a way to write "default if missing" for a dict lookup, e.g. `d.get(k, 0)` is fine, but `??` looks like it.

## Confidence
- Tern 4/5 (correctness was fine; I would not have predicted the j05 slowness).
- Python 5/5.

## Protocol notes
- One session wrote both languages, alternating; j02 was written in one batch (write gap ~0).
- The 9.41 s Tern runtime is dominated by one test; without j05 Tern is 0.82 s vs Python 0.52 s on this set.
