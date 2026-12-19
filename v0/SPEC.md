# Tern v0 — language reference

Tern is a small scripting language. Run: `python3 tern.py prog.tn < input.txt`.
Semantics follow Python 3 (ints are unbounded, `/` is float division, `//` floor division, `%` takes the divisor's sign, lists/dicts/sets are mutable and passed by reference). This page lists every difference.

## Lexical
- Blocks are indentation-based. A header line (`if`, `elif`, `else`, `for`, `while`, function `=`) may end with an optional `:`. A header followed by `:` may put one simple statement on the same line: `if x < 0: ret 0`.
- Newlines inside `()`, `[]`, `{}` are ignored. `#` starts a comment. `;` separates statements on one line.
- Literals: `123`, `1_000`, `1.5`, `"text"` or `'text'`, `true`, `false`, `nil`.
- Strings interpolate `{expr}`: `"n={n+1}"`. Write a literal brace as `\{` / `\}`. Escapes: `\n \t \\ \" \'`. No raw or triple-quoted strings.
- Keywords: `if elif else for in while ret break next and or not true false nil memo`. Any other name is a normal identifier.

## Statements
```
x = 1                  # assignment; also  a, b = b, a   and   x = y = 0
x += 1                 # += -= *= /= //= %= **=
xs[i] = v; m[k] = v    # index assignment; slices xs[a:b:c] work as in Python
if c                   # if / elif / else
  ...
elif d: ...
else
  ...
for x in xs            # also  for i, x in xs.enum  and  for (a, b) in pairs
  ...
while c
  ...
break / next           # `next` = continue
ret expr               # early return (also bare `ret`)
```

## Functions
```
add(a, b) = a + b              # one-line function
area(w, h=1) =                 # block function; default parameters allowed
  s = w * h
  s                            # the value of the last statement is returned
sign(x) =
  if x > 0: 1                  # an if/elif/else in last position returns from each branch
  elif x < 0: -1
  else: 0
memo fib(n) = n < 2 ? n : fib(n-1) + fib(n-2)   # memo = cache results by arguments (lists are ok)
```
- Functions are hoisted: you may call a function defined later in the file.
- Functions may be nested. Variable scoping is Python's: assigning a name inside a function makes it local. To share mutable state with a function, mutate a container (`cnt[0] += 1`, `seen.push(x)`), don't rebind an outer variable.
- Lambdas: `x => x * 2`, `(a, b) => a + b`, `() => 0`. Body is one expression.
- Recursion depth is effectively unlimited (deep DFS is fine).

## Expressions (highest precedence first)
- `f(a, k=v)` call, `xs[i]`, `xs[a:b]`, `x.f(a)` method/UFCS (below)
- `**`, unary `-` `~`, `* / // %`, `+ -`, `<< >>`, `&`, `^`, `|`
- `a..b` range a..b-1, `a..=b` range a..b inclusive (ranges are lazy, like Python `range`; for a step use `range(a, b, step)`)
- comparisons `== != < <= > >= in not in` (chainable: `0 <= i < n`)
- `not`, `and`, `or`
- `x |> f` = `f(x)`; `x |> f(a)` = `f(x, a)`
- `c ? a : b` conditional; lambdas lowest
- Comprehensions as in Python: `[x*x for x in xs if x > 0]`, `{k: v for ...}`, `{x for ...}`, `sum(x for x in xs)`.
- Literals: list `[1, 2]`, tuple `(1, 2)`, dict `{"a": 1, k: v}` (keys are expressions), set `{1, 2}`, empty dict `{}`, empty set `set()`.

## Method syntax (UFCS)
`x.f(a, b)` means `f(x, a, b)` when `f` is a builtin below or a function you defined; `x.f` with no parentheses means `f(x)`. Otherwise it is a normal method/attribute of the underlying object (e.g. `d.get(k, 0)`, `xs.append(v)`, `q.popleft()`, `s.isdigit()`). Example: `IN.ints.sort.rev.take(3)`.

## Input / output
- `IN` is the whole of standard input as a string.
- `print(a, b, ...)` prints values separated by spaces. A list/tuple argument prints its elements separated by spaces (`print([1,2,3])` → `1 2 3`); nested containers print in bracket form. `true`/`false`/`nil` print as such. Use `print(x, end="")`, `sep=` as in Python.
- `str(x)` formats the same way for scalars; containers become bracket form `[1, 2]`.

## Builtins
Input: `ints(s)` all integers in s (handles `-`), `nums(s)` all numbers as floats, `lines(s)` list of lines (trailing empty lines dropped), `words(s)` whitespace split, `split(s, sep)`, `chars(s)`.
Conversion: `int str float bool list tuple set dict num(s)`.
Lists/iterables: `len sum prod max min` (`max(xs)`, `max(a, b)`, `max(xs, key=f)`), `sort(xs, f=nil, desc=false)` → **new** sorted list, `rev(xs)` → new reversed list, `map(xs, f)`, `filter(xs, f)` (both return lists, collection first), `fold(xs, init, f)`, `scan(xs, init, f)` prefix folds incl. init, `any(xs, f?)`, `all(xs, f?)`, `count(xs, v_or_f)`, `enum(xs, start=0)` → list of (i, x), `zip`, `uniq(xs)` order-preserving dedupe, `flat(xs)`, `take(xs, n)`, `drop(xs, n)`, `first`, `last`, `chunks(xs, n)`, `window(xs, n)`, `pairs(xs)` adjacent pairs, `idx(xs, v)` index or -1, `has(c, v)` membership, `maxby(xs, f)`, `minby(xs, f)`, `argmax(xs)`, `argmin(xs)`, `push(xs, v...)` append in place (returns xs), `pop(xs, i=-1)`.
Construction: `fill(n, v)` list of n copies (v copied if it is a list/dict/set), `grid(r, c, v=0)` r×c list of lists (independent rows), `range(a, b, step)`.
Dicts: `keys(d)`, `vals(d)`, `items(d)` (lists), `tally(xs)` → dict value→count, `group(xs, f)` → dict f(x)→list, `dd(default)` dict that creates missing keys: `dd(0)`, `dd([])` (fresh copy each time), `dd(f)` calls f.
Strings: `join(xs, sep="")` (collection first: `xs.join(" ")`; non-strings are converted), `upper lower strip replace(s, a, b) starts(s, p) ends(s, p) find(s, sub) isdigit isalpha isspace isupper islower ord chr`, `pad(x, n)` right-align to width n (negative n left-aligns).
Math: `abs round pow(a, b, mod) gcd lcm sqrt isqrt floor ceil log sign inf pi bin`.
Structures: `heap(xs=[])` min-heap (a list), `hpush(h, x)`, `hpop(h)`, `hpeek(h)`; `deque(xs)` with `push`, `popleft(q)`, `pushleft(q, x)`, `pop`.
Combinatorics: `perms(xs, r)`, `combos(xs, r)`, `product(xs, ys, repeat=1)` (lists of tuples).
Other: `exit(code=0)`, `fail(msg)` raises an error.

Calling one of `sort rev map filter upper lower strip replace uniq ...` as a bare statement (discarding the result) is a compile error, because they never modify their argument.

## Errors
Syntax and runtime errors print `tern: file:LINE: kind: message` plus the offending source line to stderr and exit non-zero.

## Example
```
# input: N then N integers; print the 3 largest distinct values and their sum
xs = IN.ints.drop(1).uniq.sort(desc=true).take(3)
print(xs)
print("sum={xs.sum}")

memo paths(r, c) = r == 0 or c == 0 ? 1 : paths(r-1, c) + paths(r, c-1)
print(paths(10, 10))

g = dd([])
for (a, b) in [(1, 2), (1, 3), (2, 3)]
  g[a].push(b)
seen = set()
dfs(u) =
  if u in seen: ret
  seen.add(u)
  for v in g[u]: dfs(v)
dfs(1)
print(seen.sort)
```
