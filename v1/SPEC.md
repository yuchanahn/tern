# Tern v1
Tern is Python 3 with a shorter syntax. Values, operators, scoping, slicing, comprehensions, all Python built-in functions and all str/list/dict/set methods behave as in Python. Only the differences are listed here. Run: `python3 tern.py prog.tn < input`.

## Syntax differences
- Blocks use indentation. The `:` after `if/elif/else/for/while` headers is optional; with `:` one simple statement may follow on the same line (`if x < 0: ret 0`).
- `ret` = return, `next` = continue, `true false nil` = True False None. No `def class import del global nonlocal try with lambda`.
- Functions: `f(a, b=1) = expr` on one line, or `f(a) =` followed by an indented block whose last statement's value is returned (an `if/elif/else` in last position returns from each branch). `memo f(n) = ...` caches results by arguments (lists are fine). Functions may be nested and are hoisted (call before definition is fine). Recursion depth is unlimited.
- Scoping is Python's: assigning a name inside a function makes it local. To update outer state, mutate a container (`st[0] += 1`, `seen.add(x)`).
- Lambda: `x => x * 2`, `(a, b) => a + b`.
- Conditional expression: `c ? a : b` (Python's `a if c else b` is not supported).
- Ranges: `a..b` is range(a, b); `a..=b` includes b. For a step use `range(a, b, s)`.
- `x |> f` = `f(x)`; `x |> f(a)` = `f(x, a)`.
- Strings: `"..."` or `'...'`, no prefixes or triple quotes. `{expr}` interpolates and `{expr:spec}` applies a Python format spec (`"{x:.2f}"`, `"{s:>{w}}"`); write a literal brace as `\{` `\}`.
- To delete, use `d.pop(k)` / `xs.pop(i)`.

## Dot calls
`x.f(args)` calls `f(x, args)` when `f` is a Tern builtin (below), a Python built-in function, or your own function; otherwise it is the normal Python method. A dot call without parentheses calls with no further arguments: `xs.len`, `xs.sort`, `s.isalnum`, `d.values`. Example: `IN.ints.sort.rev.take(3)`. Your function names must not be Tern builtin names.

## Input / output
- `IN` is all of standard input as one string.
- `print(a, b)` separates arguments with spaces. A list/tuple prints its elements space-separated; a list of lists/tuples prints one row per line (`print([[1, 2], [3, 4]])` → two lines). Strings print without quotes, booleans as true/false, nil as nil. `str(x)` uses the same scalar format; containers become `[1, 2]`.

## Tern builtins
Collections take the collection first.
- input: `ints(s)` all integers in s, `nums(s)` all numbers as floats, `lines(s)` lines (empty lines kept; a final newline does not add one), `words(s)`, `findall(s, regex)`
- `sort(xs, key=nil, desc=false)` and `rev(xs)` return new lists (calling them as a statement is an error); `map(xs, f)`, `filter(xs, f)` return lists; `fold(xs, init, f)`; `scan(xs, init, f)` = [init, f(init,x0), ...]; `any(xs, f?)`, `all(xs, f?)`, `count(xs, value_or_f)`
- `enum(xs)` list of (i, x); `uniq(xs)` dedupe keeping order; `flat(xs)`; `take(xs, n)`; `drop(xs, n)`; `first(xs)`, `last(xs)` (also first/last key of a dict); `chunks(xs, n)`; `window(xs, n)`; `pairs(xs)` adjacent pairs; `argmax(xs)`, `argmin(xs)`; `push(xs, v)` appends, returns xs
- `tally(xs)` dict value→count; `group(xs, f)` dict f(x)→list; `runs(xs, f?)` consecutive runs as [value, length] pairs (`"aab".runs` → [["a", 2], ["b", 1]]); `bisect(xs, v, right=false)` insertion index in a sorted list
- `join(xs, sep="")` (`" ".join(xs)` also works); `fill(n, v)` n copies, `grid(r, c, v=0)` r×c rows (containers are copied, rows independent); `dd(v)` dict giving missing keys a copy of v (`dd(0)`, `dd([])`) or `f()` if v is a function
- `heap(xs=[])` new min-heap from a copy of xs, `hpush(h, x)`, `hpop(h)`, `hpeek(h)`; `deque(xs)` (use `.popleft()`, `.appendleft(x)`, `push`)
- `gcd lcm sqrt isqrt floor ceil sign inf`, `perms(xs, r?)`, `combos(xs, r)`, `product(xs, ys)`; `exit(code)`, `fail(msg)`

Errors are reported as `tern: file:LINE: kind: message` on stderr.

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
print(paths(3, 3), dfs(1, set()), "aab".runs.map(p => "{p[0]}{p[1]}").join)
```
