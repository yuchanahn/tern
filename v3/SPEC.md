# Tern v3
Tern is Python 3 with a shorter syntax, compiled to native code. Values, operators, scoping, slicing, comprehensions, `%`-formatting, the built-ins and methods listed or implied below behave as in Python; only differences are listed. Run: `sh tern prog.tn < input`.

## Syntax
- Indentation blocks. The `:` after `if/elif/else/for/while` is optional; with `:` one simple statement may follow on the same line (`if x < 0: ret 0`), and only it belongs to the `if`.
- `ret` = return, `next` = continue, `break`, `# comment`, `true false nil`, `not in`, `a, b = b, a`. No `def class import del global nonlocal try with lambda yield` (see `catch`).
- Functions: `f(a, b=1) = expr`, or `f(a) =` plus an indented block whose last statement's value is returned (a final `if/elif/else` returns from each branch). `memo f(n) = ...` caches by arguments. Functions nest, are hoisted, and recurse without depth limit.
- Your names win: a name you define replaces a builtin of that name in its scope (a top-level name: the whole program), dot calls included.
- Python scoping: assigning a name in a function makes it local; to update outer state mutate a container (`st[0] += 1`).
- `x => x * 2`, `(a, b) => a + b`. `c ? a : b` (no `a if c else b`; `a ? b : c ? d : e` nests right). `a ?? b` is a unless a is nil.
- `a..b` = range(a, b), `a..=b` includes b, `..` binds looser than arithmetic; steps: `range(a, b, s)`. `x |> f` = `f(x)`, `x |> f(a)` = `f(x, a)`.
- `"..."` interpolates `{expr}` and `{expr:spec}` (`"{x:.2f}"`, `"{s:>{w}}"`). A `{` before a space, `}`, `\` or `"` stays a brace (`"{}"`, `"f() { x }"`); other literal braces are `\{`. `'...'` never interpolates (`'{"a": 1}'`). Escapes `\n \t \r \0 \\ \" \' \xHH \uHHHH`. No prefixes or triple quotes.
- Delete with `d.pop(k)` / `xs.pop(i)`. Generator expressions are eager lists. Undefined names are errors before the program runs.

## Dot calls
`x.f(args)` calls `f(x, args)` if `f` is your function, a Tern builtin or a Python built-in, else the method. Without parentheses it is called with no more arguments: `xs.len`, `s.isalnum`, `IN.ints.sort.rev.take(3)`. So `d.get` is a call: write `k => d[k]` for a key function.

## Input / output
`IN` is all of stdin. `print(a, b, sep=" ", end="\n")`: a list/tuple/set prints its items space-separated (a set sorted), a list of lists/tuples one row per line. `puts(xs)` prints each item on its own line. Strings print without quotes, booleans as true/false, nil as nil; `str` of a container gives `[1, a]`, `{a: 1}`.

## Built-ins
Python: `abs all any bin bool chr dict divmod enumerate float format hash hex int isinstance len list max min oct ord pow range repr reversed round set sorted str sum tuple type zip`. Sets and dicts keep insertion order.

Tern (collection first; shown as dot calls):
- `s.ints` all integers (a `-` after a letter or digit is no sign: `"2020-01-05"` → [2020, 1, 5]), `s.nums` floats (same rule), `s.lines` (split on `\n`, `\r` dropped, empty lines kept, none added after a final newline), `s.words`, `s.toint` int or nil (`" -7"` → -7, `"4.5"` → nil), `s.tonum` float or nil
- regex (POSIX extended + `\d \w \s`, longest match, no lookaround or `*?`): `s.findall(re)`, `s.match(re, i=0)` match starting exactly at i or nil, `s.sub(re, repl, count=0)` (repl uses `\1` or is a function); each gives the matched text, or the group(s) if any
- `json(s)` parses JSON (objects → dicts in order, exact ints, null → nil); `tojson(x, indent=nil, sort_keys=false, ensure_ascii=true)` is Python's `json.dumps`
- `catch(f, h=nil)` = `f()`, or if any error or `fail(msg)` happens inside, `h(msg)` (h a function) or h: `catch(() => int(s), -1)`
- `days(y, m, d)` day number (1970-01-01 is 0), `ymd(n)` → (y, m, d); weekday `(n + 3) % 7`, Monday 0
- new lists, never in place (as a bare statement they are an error): `sort(key=nil, desc=false) rev map(f) filter(f) uniq flat take(n) drop(n) chunks(n) window(n)`, `pairs` adjacent pairs, `enum` (i, x) pairs
- `fold(init, f)`, `scan(init, f)` = [init, f(init, x0), ...], `any(f?) all(f?) count(v_or_f) first last argmax argmin` (first/last also of a dict's keys), `push(v)` appends and returns xs, `bisect(v, right=false)`
- `tally` dict item→count, `group(f)` dict f(x)→list, `runs(f?)` consecutive [value, length] runs
- `join(sep="")` str()s items; `fill(n, v)`, `grid(r, c, v=0)` copy a container v into every slot; `dd(v)` dict giving missing keys a copy of v, or `v()` if v is a function
- `heap(xs=[])` min-heap from a copy (empty is false), `hpush(h, x) hpop(h) hpeek(h)`; `deque(xs)` as Python's, plus `push`
- `gcd lcm sqrt isqrt floor ceil sign inf perms(xs, r?) combos(xs, r) product(xs, ys) exit(code) fail(msg)`

Errors print as `tern: file:LINE: kind: message` on stderr.

## Example
```
xs = IN.ints.drop(1)
print("{xs.sum / xs.len:.2f}", xs.sort(desc=true).take(3))
memo paths(r, c) = r == 0 or c == 0 ? 1 : paths(r-1, c) + paths(r, c-1)
g = dd([])
for (a, b) in [(1, 2), (2, 3)]: g[a].push(b)
dfs(u, seen) =
  if u in seen: ret 0
  seen.add(u)
  1 + sum(dfs(v, seen) for v in g[u])
print(paths(3, 3), dfs(1, set()), '{"n": 1}', "7x".toint ?? 0)
puts("aab".runs.map(p => "{p[0]}{p[1]}"))
```
