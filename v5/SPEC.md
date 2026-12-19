# Tern v5
Tern is Python 3 compiled to native code, plus short forms that save tokens. Python code works as written: `def`, `return`, `lambda`, comprehensions, slicing, f-strings, `r'...'`, `"""..."""`, `%` and `.format`, `is`, `del`, `global`/`nonlocal`, `f(*xs)`, `try/except/else/finally`, `raise`, `assert`, classes (inheritance, `super()`, `@property`, `@staticmethod`, `@classmethod`, dunder methods, exception classes with fields), `@dataclass` (with `order=True`, `field(default_factory=...)`), `yield`, `@cache`, type hints. Write Python where unsure and short forms where sure. Run: `sh tern prog.tn < input`.

Not available: `with`, `async`, `match`, `*args`/`**kw` parameters, `decimal`, `__next__`/`iter()` iterator objects. A function with `yield` runs to its end and returns the list of yielded values, so a generator must be finite and is consumed whole. A `finally` does not run when its exception goes uncaught. No recursion limit, no int-digit limit.

Modules need no import (an `import` line is accepted): `math`, `heapq`, `bisect`, `collections` (deque defaultdict Counter OrderedDict with `move_to_end`, `popitem(last=)`), `itertools` (permutations combinations product accumulate groupby), `functools` (reduce cache lru_cache), `json` (loads dumps), `re` (as in Python, match objects too), `datetime` (date datetime timedelta; no microseconds or time zones), `calendar` (monthrange isleap weekday), `fractions` (Fraction), `copy` (copy deepcopy), `string` (ascii_lowercase digits ...), `typing`, `dataclasses`, `sys` (stdin, stdout.write; setrecursionlimit does nothing), `threading` (the stack-size idiom just runs the function). `input()` reads the next line. A module attribute (`math.floor`, `json.loads`) always means the module's own function.

## Differences from Python
- `print`: a list/tuple/set argument prints its items space-separated (a set sorted), a list of lists/tuples one row per line; `True False None` print as `true false nil`, also inside f-strings and `str()`; strings inside containers print without quotes (`[1, a]`). `print(*xs)`, `" ".join(...)` and `repr()` work as in Python.
- Only f-strings interpolate (`{{` `}}` are literal braces, `{x!r}`, `{x:>{w}.2f}` as in Python). `"..."` and `'...'` are plain text. Unknown escapes keep the backslash (`"\d"`).
- A name you define (function, variable, method) replaces a builtin or Tern function of that name.

## Short forms
- `ret` = return, `next` = continue (`next(it, d)` is still Python's next), `true false nil`. The `:` after `if/elif/else/for/while/try/except` is optional before an indented block.
- `f(a, b=1) = expr`, or `f(a) =` plus an indented block whose last statement's value is returned; a final `if/elif/else` returns from each branch, also when nested.
- `x => x * 2`, `(a, b) => a + b`, `() => 0`; `c ? a : b` binds looser than `or` and tighter than `=>`; `a ?? b` = a unless a is nil; `d[k] ?? b` / `xs[i] ?? b` give b for a missing key or index (nothing inserted).
- `a..b` = range(a, b), `a..=b` includes b (looser than arithmetic). `memo f(n) = ...` caches by arguments.
- Dot calls: `x.f(args)` = `f(x, args)` for your functions and the builtins here, else the method. Without parentheses it is still a call: `xs.len`, `s.isdigit`, `IN.ints.sort.rev.take(3)`; so a key function is `k => d[k]`, not `d.get`. On a class instance, `o.name` is its attribute or method as in Python.

Builtins (collection first, shown as dot calls):
- `IN` all of stdin; `s.ints` all integers (`-` after a letter or digit is no sign), `s.lines` (split on `\n`, `\r` dropped, no empty last line after a final newline), `s.words` (split on any whitespace); `puts(xs)` prints one item per line
- new lists, never in place: `sort(key=nil, desc=false) rev map(f) filter(f) take(n) drop(n) flat`, `enum` (i, x) pairs, `pairs` adjacent pairs
- `push(v)` appends and returns xs; `first last`; `count(v_or_f)`; `any(f?) all(f?)`; `fold(init, f)`; `tally` item→count dict; `join(sep="")` str()s items
- `fill(n, v)`, `grid(r, c, v=0)` copy v into every slot; `dd(v)` dict giving missing keys a copy of v, or `v()` if v is a function
- `heap(xs=[])` min-heap list, `hpush(h, x) hpop(h) hpeek(h)`
- `s.findall(re)`, `s.finditer(re)` match objects, `s.match(re, i=0)` match starting exactly at i, `s.search(re)`, `s.fullmatch(re)`: the matched text, or its group(s), or nil; `s.sub(re, repl, count=0)`
- `json(s)` / `tojson(x, indent=nil, sort_keys=false)` = json.loads / json.dumps
- `catch(f, h=nil)` = `f()`, or if an error or `fail(msg)` happens inside, `h(msg)` (a function) or h
- `days(y, m, d)` day number (1970-01-01 is 0), `ymd(n)` → (y, m, d); weekday `(n + 3) % 7`, Monday 0
- `isinstance`, `type(x).__name__`, `inf`, `exit(code)`

A caught built-in error `e` is its message string (`str(e)`, `e.args[0]`); an instance of your exception class is that object. Errors print as `tern: file:LINE: kind: message` on stderr.

## Example
```
xs = IN.ints.drop(1)
print(f"{xs.sum / xs.len:.2f}", xs.sort(desc=true).take(3))
memo paths(r, c) = r == 0 or c == 0 ? 1 : paths(r-1, c) + paths(r, c-1)
g = dd([])
for a, b in [(1, 2), (2, 3)]: g[a].push(b)
dfs(u, seen) =
  if u in seen: ret 0
  seen.add(u)
  1 + sum(dfs(v, seen) for v in g[u])
@dataclass(order=True)
class Job:
    pri: int
    name: str
print(paths(3, 3), dfs(1, set()), min(Job(2, "b"), Job(1, "a")).name, g[9] ?? [], "a1b22".findall(r'\d+'))
```
