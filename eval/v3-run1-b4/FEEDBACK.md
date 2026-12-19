# FEEDBACK — v3-run1-b4 (bench4, Tern v3 vs Python)

Result: Tern 9/10 first try, 10/10 final (k10 needed 3 attempts); Python 9/10 first try, 10/10 final (k10 needed 2).
Tokens (final, no comments): Tern 5,708, Python 6,893 (Tern 17% smaller); Tern + spec 7,515; break-even ~15 problems.
Run time (slowest test each, summed): Tern 1.28 s, Python 1.74 s.

## What was hard or ambiguous in the spec
- `memo` is a reserved word, but the spec only shows it as a prefix: "`memo f(n) = ...` caches by arguments". Nothing says
  the bare word is reserved, and "memo" is the most natural name for a cache dict. I wrote `memo = {}` in k10 and got a
  compile error. The error message was clear (`memo must be followed by a function definition`), so it cost one round only.
  Suggest: either allow `memo` as an ordinary name when not followed by a function definition, or list the reserved words.
- `catch(f, h)`: the spec says `h(msg)` but not what `msg` is for `fail(msg)` (is it exactly msg, or prefixed with
  `file:LINE: kind:`?). I relied on it being exactly msg (k02, k10) and it was. Worth one sentence.
- Single-statement form: "`if x < 0: ret 0` ... only it belongs to the `if`" is clear; I was unsure whether the same holds
  for `while` (`while k < n and rows[k][c] == 0: k += 1`). The syntax line lists `while`, so I used it and it worked.
- Escapes: the list `\n \t \r \0 \\ \" \' \xHH \uHHHH` does not say what an unknown escape (`\.`, `\d`) does inside a
  string, which matters for regexes. I avoided it (`[.]`, and regexes without backslashes). Say whether `"\d"` reaches the
  regex as `\d`.
- Brace rule for regex quantifiers: `"{1,2}"` would interpolate. I avoided `{m,n}` entirely. A one-line note
  ("use '...' for regexes with `{m,n}`") would help.
- `s.match(re)` returns the group if the regex has a group, so a full-match check needs a regex with no groups. I wrote
  `t.match("[0-9]+") == t` as the full-match idiom; a `fullmatch`-style builtin (or a note that this is the idiom) would help.

## Python habits that leaked
- None caused a failure. I reached for `memo` as a dict name (k10), `ln.split(";")[0]` and `.index` methods, `list(bal)`
  to iterate keys while editing values — all worked as Python.
- I wrote the Tern k09 with integer rows and gcd normalisation because Tern has no `Fraction`; Python used
  `fractions.Fraction`. Both were easy; no wish here.

## Where Tern helped
- k02 (calculator): nested functions with `fail`/`catch` instead of an exception class and a parser class: 674 vs 1,148
  tokens, and it read more directly.
- k04/k05/k06: `heap()`, `hpush/hpop/hpeek`, `fill`, `IN.ints`, `puts` made the I/O and heap code short.
- k08 (VM): `ret out.push("error ...")` to stop with output so far was neat.
- Fast enough everywhere; k08 (1M steps) 0.09 s vs 0.26 s.

## Where Tern hurt
- k10 only: the `memo` keyword (above). The continuation-space bug was my spec misreading, the same in both languages.
- `cur += ws`, `segs += refs(...)` and `buf += c` behaved as in Python; no issue.

## Wishes
- k10/k08: a `fullmatch` (or `s.like(re)`) builtin returning bool.
- k01: an obvious money formatter is not needed; `"{m % 100:02d}"` worked.

## Confidence
- Tern 4/5 (would be 5 without the reserved-word surprise).
- Python 5/5.

## Protocol notes
- One session wrote both languages; I alternated as required. For k10 I did not carry the Python fix into Tern attempt 2
  (fixed only the compile error), so the Tern failure count shows its own continuation bug independently.
- k05 files were written in one batch (write gap ~0).
- The metrics write-gap includes my thinking; with both languages interleaved it measures the pair, not one language.
