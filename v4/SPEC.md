# Tern v4
Tern is Python 3 compiled to native code, plus short forms that save tokens. Python code works as written (`def`, `return`, `lambda`, `x if c else y`, comprehensions, slicing, f-strings, `r'...'`, `"""..."""`, `%`/`format`, `is`, `del`, `global`/`nonlocal`, `f(*xs)`, `try/except/else/finally`, `raise`, `assert`, `class E(Exception): pass`, `@cache`), so write Python where unsure and short forms where sure. Run: `sh tern prog.tn < input`.

Not available: classes other than exception classes (use dicts, tuples or lists), `with yield async match`, `*args`/`**kw` parameters, generators (generator expressions are eager lists), `fractions`/`decimal`. A `finally` does not run when its exception goes uncaught. No recursion limit, no int-digit limit.

Modules (import as in Python): `math` (gcd lcm sqrt isqrt floor ceil inf pi e log log2 log10 exp sin cos tan atan atan2 hypot factorial comb prod), `heapq` (heappush heappop heapify nlargest nsmallest), `bisect` (bisect_left bisect_right bisect insort), `collections` (deque defaultdict Counter OrderedDict), `itertools` (permutations combinations product accumulate groupby; groupby gives (key, list) pairs), `functools` (reduce cache lru_cache), `json` (loads dumps), `re` (compile match search fullmatch findall finditer sub split escape, flags I M S X; match objects as in Python), `datetime` (date datetime timedelta, no microseconds or time zones; strftime strptime fromisoformat isoformat weekday isocalendar), `calendar` (monthrange isleap weekday), `sys` (stdin, stdout.write, stdout.buffer; setrecursionlimit and set_int_max_str_digits do nothing), `threading` (the stack-size idiom just runs the function). `input()` reads the next line.

## Differences from Python
- `print`: a list/tuple/set argument prints its items space-separated (a set sorted), a list of lists/tuples one row per line; `True False None` print as `true false nil`; strings inside containers print without quotes (`[1, a]`, `{a: 1}`). `print(*xs)` and `" ".join(...)` work as in Python.
- `"..."` (no prefix) interpolates `{expr}` / `{expr:spec}` like an f-string when `{` is followed by a letter, `_`, `(`, `[` or `-`; any other `{` stays a brace (`"{}"`, `"f() { x }"`, `"{1}"`), and `"...".format(...)` is Python's format. `{{` is not an escape; a literal `{name` is `\{name` or `'...'`, which never interpolates. Unknown escapes keep the backslash (`"\d"`).
- A name you define replaces a builtin or Tern function of that name.
- regex (`re` and the string forms below) is Python's `re` syntax.

## Short forms
- `ret` = return, `next` = continue, `true false nil`. The `:` after `if/elif/else/for/while` is optional before an indented block.
- `f(a, b=1) = expr`, or `f(a) =` plus an indented block whose last statement's value is returned (a final `if/elif/else` returns from each branch). `memo f(n) = ...` caches by arguments.
- `x => x * 2`, `(a, b) => a + b`; `c ? a : b`; `a ?? b` = a unless a is nil, and `d[k] ?? b` / `xs[i] ?? b` give b for a missing key or index (nothing inserted).
- `a..b` = range(a, b), `a..=b` includes b (looser than arithmetic).
- Dot calls: `x.f(args)` = `f(x, args)` for your functions and the builtins here, else the method. Without parentheses it is still a call: `xs.len`, `s.isdigit`, `IN.ints.sort.rev.take(3)`; so a key function is `k => d[k]`, not `d.get`.

Builtins (collection first, shown as dot calls):
- `IN` all of stdin; `s.ints` all integers (`-` after a letter or digit is no sign), `s.lines` (split on `\n`, `\r` dropped, no empty last line after a final newline), `s.words`; `puts(xs)` prints one item per line
- new lists, never in place: `sort(key=nil, desc=false) rev map(f) filter(f) take(n) drop(n) flat`, `enum` (i, x) pairs, `pairs` adjacent pairs
- `push(v)` appends and returns xs; `first last`; `count(v_or_f)`; `any(f?) all(f?)`; `fold(init, f)`; `tally` item→count dict; `join(sep="")` str()s items
- `fill(n, v)`, `grid(r, c, v=0)` copy v into every slot; `dd(v)` dict giving missing keys a copy of v, or `v()` if v is a function
- `heap(xs=[])` min-heap list, `hpush(h, x) hpop(h) hpeek(h)`
- `s.findall(re)`, `s.match(re, i=0)` match starting exactly at i, `s.search(re)`, `s.fullmatch(re)`: the matched text, or its group(s), or nil; `s.sub(re, repl, count=0)` (repl a template or a function of that value)
- `json(s)` / `tojson(x, indent=nil, sort_keys=false)` = json.loads / json.dumps
- `catch(f, h=nil)` = `f()`, or if an error or `fail(msg)` happens inside, `h(msg)` (a function) or h; msg is the fail text, else like `"IndexError: ..."`
- `days(y, m, d)` day number (1970-01-01 is 0), `ymd(n)` → (y, m, d); weekday `(n + 3) % 7`, Monday 0
- `inf`, `exit(code)`

Errors print as `tern: file:LINE: kind: message` on stderr.

## Example
```
xs = IN.ints.drop(1)
print("{xs.sum / xs.len:.2f}", xs.sort(desc=true).take(3))
memo paths(r, c) = r == 0 or c == 0 ? 1 : paths(r-1, c) + paths(r, c-1)
g = dd([])
for a, b in [(1, 2), (2, 3)]: g[a].push(b)
dfs(u, seen) =
  if u in seen: ret 0
  seen.add(u)
  1 + sum(dfs(v, seen) for v in g[u])
print(paths(3, 3), dfs(1, set()), '{"n": 1}', g[9] ?? [], "a1b22".findall(r'\d+'))
```
