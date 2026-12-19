# FEEDBACK — v2-run1-b3 (bench3, Tern v2)

## Result
- First try: Tern 10/10, Python 10/10. Final: same. No fix rounds.
- Tokens (final, no comments): Tern 4,933 vs Python 4,916; Tern + spec 6,453 (spec 1,520). No break-even (Tern is not shorter overall).
- Most of that is one problem: j01-json-pretty is 937 Tern vs 323 Python, because Python has `json.loads` and Tern has no parser
  library, so Tern had to hand-write a JSON parser. Without j01: Tern 3,996 vs Python 4,593 (13% less), break-even about 23 problems.
- Runtime (warm cache): Tern 0.64 s vs Python 0.69 s. Cold (first run compiles C): 2.45 s vs 0.79 s — see protocol notes.

## Where Tern helped
- j09-log-hours (0.56x): `days(y, m, d)` / `ymd(n)` replaced 25 lines of civil-date code I wrote in Python to handle any year.
  Same in j04 (`days`, `ymd`, weekday formula given in the spec).
- `dd(0)`, `.filter`, `.map(...).join`, `ternary ?:` and dot calls kept j03, j06, j08 shorter.
- `{x:,}` and `%04d` formatting worked exactly as in Python (j06, j04, j09), so no surprises there.
- Exact big integers by default (j03 amounts, j07 wrap arithmetic): no `set_int_max_str_digits` trap like Python's.

## Where Tern hurt or was risky (none caused a failure here)
1. **No JSON / regex-style parsing helpers.** j01 cost 3x Python. A `json` read/write builtin (or at least `s.parse_json`) would
   remove the biggest token gap in this set. j05 Python used `re.match` at a position; Tern has `s.findall(re)` only, so I wrote
   the name check by hand.
2. **Braces in `"..."` strings.** This was the main mental load: in j01, j02, j05, j10 I had to remember to write `'{'`, `'}'`,
   `'{}'`, `'\\u{'`. The rule is clear in the spec ("a literal brace there is `\{` `\}`"), but the error for a slip is poor:
   `print("{}")` gives `syntax error: expected an expression (found end of file)`. Suggest: "empty `{}` in a "..." string;
   write '{}' or \{\}".
3. **Builtins shadow methods with different arity.** `s.count("\n", i, end)` (Python habit) fails at runtime with
   `TypeError: count() takes 2 arguments (4 given)` because Tern's `count` wins. I avoided it only because I noticed it
   while writing j02 (used `s[i:e].count("\n")`). Either accept Python's extra arguments or list the collisions
   (`count`, `index`?, `find`?) in the spec.
4. **"Your names win everywhere".** I had to rename variables I would naturally call `dd` (j03 day) and `all` (j06 table)
   so they would not replace builtins in the whole program. A warning when a top-level name shadows a builtin that is also
   used elsewhere would help.
5. **Undocumented but needed (I guessed, all worked):** `#` comments, `break`, `not in`, tuple unpacking without parens
   (`y, m, d = ymd(o)`, `perm[a], perm[b] = ...`), `0x10FFFF` literals, nested `?:` associativity, `chr(13)`/`"\r"`
   (spec lists only `\n \t \\ \" \'`, `"\r"` actually works), `deque` indexing and `.pop()`.
6. **`IN.lines` semantics.** Spec says only "empty lines kept". I checked after freezing: it splits on `\n` only and drops the
   final empty piece after a trailing newline. Both choices are good; please say so, because Python's `splitlines` splits on
   `\r`, `\v`, `\x1c`, `\u2028`... and a model may assume either.

## Python habits that leaked into Tern
- Wanted `try/except` for j07 (C expression errors); used a global error flag `er = [nil]` and checks after each call. Fine, but
  it is the largest source of extra lines in j07. A `fail`-catching form, or a documented "error value" pattern, would help.
- Reached for `s.count(sub, start, end)` (see 3) and `str.isdigit` / `isalpha` (Unicode-aware in Python; I wrote ASCII sets
  instead in both languages).

## Confidence
Tern 4/5, Python 5/5. I expected 1–2 Tern failures (braces, `IN.lines`, `count`); careful reading of the spec avoided them.

## Protocol issues
- `runtime_final_total_s` takes the slowest test of the final attempt from the last run; on the first run that includes the
  C compile for each Tern program (about 0.1–0.4 s each), which made Tern look 3x slower than Python. Run the Tern tests once to
  warm the cache, or exclude the compile, before recording runtime.
- `write_gap_median_s` is meaningless here (files written in quick batches; 0.1 s).
- Attempt 1 was written before the compiler could even be built (missing libgc-dev / libgmp-dev in this container), which
  guaranteed a cold attempt. The setup line could mention the apt packages.
- With 10/10 and 15/15 on both sides the sets no longer separate the languages on correctness; only tokens and runtime do.
