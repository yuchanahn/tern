# FEEDBACK — v4-run1-b5 (bench5, Tern v4 vs Python)

Result: both languages 10/10 on the first try. Tern 8,917 tokens vs Python 11,561 (0.77); with the spec (1,692) Tern is
10,609, so it breaks even after about 6.4 problems in one context. Warm runtime: Tern 3.52 s vs Python 1.36 s.

## What was hard or ambiguous in the spec
- "A name you define replaces a builtin or Tern function of that name." Does `import json` count as defining `json`? In
  m10 I imported `json` (for `json.dumps(..., ensure_ascii=False)`) and also called the builtin `json(s)`. It worked, but
  I could not tell from the spec, and I nearly avoided one of them.
- "Dot calls: `x.f(args)` = `f(x, args)` for your functions and the builtins here, else the method." It does not say what
  happens for module attributes (`re.fullmatch`, `bisect.bisect_left`, `calendar.monthrange`) when a builtin of the same
  name exists (`match`, `fullmatch`). All worked; a one-line note would remove the doubt.
- `tojson(x, ...)` "= json.dumps" does not say whether non-ASCII is escaped (Python's default). The problem needed
  `ensure_ascii=False`, so I went through the module to be safe.
- "a final `if/elif/else` returns from each branch": unclear whether this applies to an `if` nested inside a branch.
  I wrote explicit `ret` in nested cases (m01, m02, m09).
- Precedence of `c ? a : b` against `and`/`or` and `!=` is not given. I parenthesised (`(x and y) ? 1 : 0`).
- `:` is "optional after if/elif/else/for/while": nothing about `try`/`except`, so I wrote the colons there.
- No zero-argument arrow form is shown (`() => ...`); I used Python `lambda:` with `catch`.
- `catch(f, h)`: clear and useful, but the spec does not say how to read a value out of a raised custom exception
  (`e.args`), so I avoided exceptions with payloads and returned tagged tuples instead (m01, m02).
- `isinstance`/`type` are not mentioned; m10 needed them (bool vs number). They worked as in Python.

## Python habits that leaked
- Mostly Python-shaped code with short forms sprinkled in (`ret`, `next`, `f(x) =`, `.len`, `??`, `..`). No habit caused a
  failure. I was careful with `print` of lists (Tern prints them space-separated) and used `.join` for output.
- I wrote nested helper functions inside a parse function (closures over a token list), as in Python; it worked.

## Wishes
- m09: a rational type. Without `fractions`, the Tern solution needed hand-written `mk/gcd` arithmetic and was the only
  problem where Tern was not shorter (1,081 vs 1,052 tokens).
- A documented zero-arg lambda (`() => x`) for `catch`.
- A note that `print` of a plain int/str is unchanged and that `json.dumps` kwargs pass through.

## Where Tern helped
- No recursion limit and no int-to-str digit limit: m01 (cell chains), m02 (100000-deep calls), m10 (deep JSON) were
  written recursively without thinking. In Python I had to add `setrecursionlimit`, a big-stack thread (m02) and
  `set_int_max_str_digits` (forgot it in m01 until writing m02; logged as a pre-run edit).
- `fail`/`catch` made error propagation in m01/m02/m09 short.
- `IN.lines` matches the "a final newline does not start another line" rule exactly (m03, m06, m09).
- `days`/`ymd` made m04 simple; `dd`, `?? nil` on index, `.words`, `.ints` saved boilerplate everywhere.
- Tern was shorter on 9 of 10 problems (0.52 to 0.88 of Python's tokens).

## Where Tern hurt
- Runtime: m05 (life) took 1.71 s in Tern with plain nested lists vs 0.29 s in Python, and m08 0.62 s vs ~0.15 s. Part of
  this is my choice: in Python I wrote a bit-parallel big-int version because I expected Python to be slow; in Tern I
  wrote the plain loop because it is compiled. So the runtime totals mix language speed with algorithm choice.
- m09: no `fractions` (see above).

## Confidence (1–5) before running
- Tern: 3 (unsure about the json name clash, dot calls on modules, nested final-if returns). Actual: 10/10.
- Python: 4. Actual: 10/10.

## Protocol problems
- One session wrote both languages, so algorithms were shared even when written fresh; the alternation helps order but
  not knowledge. For runtime, the "expected slow" language gets the cleverer algorithm (m05), which biases the timing.
- `write_gap_median_s` here includes the time spent writing the other language's file between Tern files.
