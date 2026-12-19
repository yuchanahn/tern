"""Tern v1 runtime. Public names (no leading underscore) are the documented Tern builtins;
any Python builtin not overridden here is also available."""
import sys as _sys, math as _math, heapq as _hq, itertools as _it, re as _re, copy as _copy, bisect as _bs
import builtins as _B
from collections import deque as _deque, defaultdict as _dd, Counter as _Counter
from collections import abc as _abc

inf = _math.inf

class TernError(Exception):
    pass

def _fmt(v, nested=False):
    if v is True: return "true"
    if v is False: return "false"
    if v is None: return "nil"
    if isinstance(v, (_abc.KeysView, _abc.ValuesView, _abc.ItemsView)): v = list(v)
    if isinstance(v, (list, tuple, _deque, range)):
        if nested: return "[" + ", ".join(_fmt(x, True) for x in v) + "]"
        return " ".join(_fmt(x, True) for x in v)
    if isinstance(v, (set, frozenset)):
        return "{" + ", ".join(_fmt(x, True) for x in sorted(v, key=repr)) + "}"
    if isinstance(v, dict):
        return "{" + ", ".join(_fmt(k, True) + ": " + _fmt(x, True) for k, x in v.items()) + "}"
    return _B.str(v)

def _is_rows(v):
    if isinstance(v, _abc.ItemsView): return len(v) > 0
    return isinstance(v, (list, tuple, _deque)) and len(v) > 0 and _B.all(isinstance(x, (list, tuple)) for x in v)

_out = []
def print(*args, sep=" ", end="\n"):
    parts = []
    for a in args:
        if _is_rows(a): parts.append("\n".join(_fmt(r) for r in a))
        else: parts.append(_fmt(a))
    _out.append(sep.join(parts) + end)
    if len(_out) > 4096: _flush()
def _flush():
    _sys.stdout.write("".join(_out)); _out.clear(); _sys.stdout.flush()

def str(v=""):
    if isinstance(v, (list, tuple, _deque, set, frozenset, dict)): return _fmt(v, True) if not isinstance(v, (set, frozenset, dict)) else _fmt(v)
    return _fmt(v)

def _cat(*parts):
    return "".join(p if type(p) is _B.str else str(p) for p in parts)
def _fmtspec(v, spec):
    return format(v, spec)
def _get(o, name):
    v = getattr(o, name)
    return v() if callable(v) else v

# ---- input
def ints(s): return [int(x) for x in _re.findall(r"-?\d+", s)]
def nums(s): return [float(x) for x in _re.findall(r"-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?", s)]
def lines(s):
    ls = s.split("\n")
    if ls and ls[-1] == "": ls.pop()
    return [l[:-1] if l.endswith("\r") else l for l in ls]
def words(s): return s.split()
def findall(s, pat): return _re.findall(pat, s)

# ---- collections (collection first; the Python order map(f, xs) is also accepted)
def _swap(a, b):
    return (b, a) if callable(a) and not callable(b) else (a, b)
def map(xs, f):
    xs, f = _swap(xs, f); return [f(x) for x in xs]
def filter(xs, f):
    xs, f = _swap(xs, f); return [x for x in xs if f(x)]
def sort(xs, key=None, desc=False): return sorted(xs, key=key, reverse=desc)
def rev(xs): return list(xs)[::-1] if not isinstance(xs, _B.str) else xs[::-1]
def fold(xs, init, f):
    for x in xs: init = f(init, x)
    return init
def scan(xs, init, f):
    out = [init]
    for x in xs: init = f(init, x); out.append(init)
    return out
def any(xs, f=None): return _B.any(f(x) for x in xs) if f else _B.any(xs)
def all(xs, f=None): return _B.all(f(x) for x in xs) if f else _B.all(xs)
def count(xs, v):
    if callable(v): return _B.sum(1 for x in xs if v(x))
    return xs.count(v) if hasattr(xs, "count") else _B.sum(1 for x in xs if x == v)
def enum(xs, start=0): return list(enumerate(xs, start))
def uniq(xs): return list(dict.fromkeys(xs))
def flat(xs): return [y for x in xs for y in x]
def take(xs, n): return list(xs)[:n]
def drop(xs, n): return list(xs)[n:]
def first(xs):
    for x in xs: return x
    raise TernError("first() of empty collection")
def last(xs):
    if isinstance(xs, (list, tuple, _B.str, _deque)): return xs[-1]
    for x in reversed(xs): return x
    raise TernError("last() of empty collection")
def chunks(xs, n): return [xs[i:i + n] for i in range(0, len(xs), n)]
def window(xs, n): return [xs[i:i + n] for i in range(len(xs) - n + 1)]
def pairs(xs): return [(xs[i], xs[i + 1]) for i in range(len(xs) - 1)]
def argmax(xs): return _B.max(range(len(xs)), key=lambda i: xs[i])
def argmin(xs): return _B.min(range(len(xs)), key=lambda i: xs[i])
def push(xs, *vs):
    for v in vs: xs.append(v)
    return xs
def tally(xs): return dict(_Counter(xs))
def group(xs, f):
    g = {}
    for x in xs: g.setdefault(f(x), []).append(x)
    return g
def runs(xs, f=None):
    out = []
    for x in xs:
        k = f(x) if f else x
        if out and out[-1][0] == k: out[-1][1] += 1
        else: out.append([k, 1])
    return out
def bisect(xs, v, right=False): return (_bs.bisect_right if right else _bs.bisect_left)(xs, v)
def join(xs, sep=""):
    if isinstance(xs, _B.str) and not isinstance(sep, _B.str): xs, sep = sep, xs   # Python order " ".join(xs)
    return sep.join(x if type(x) is _B.str else str(x) for x in xs)
def fill(n, v=0): return [_copy.copy(v) if isinstance(v, (list, dict, set)) else v for _ in range(n)]
def grid(r, c, v=0): return [fill(c, v) for _ in range(r)]
def dd(default=0):
    if callable(default): return _dd(default)
    return _dd(lambda: _copy.copy(default))

# ---- structures
def heap(xs=()):
    h = list(xs); _hq.heapify(h); return h
def hpush(h, x): _hq.heappush(h, x); return h
def hpop(h): return _hq.heappop(h)
def hpeek(h): return h[0]
def deque(xs=()): return _deque(xs)

# ---- math / combinatorics
gcd = _math.gcd; lcm = _math.lcm; sqrt = _math.sqrt; isqrt = _math.isqrt; floor = _math.floor; ceil = _math.ceil
def sign(x): return (x > 0) - (x < 0)
def perms(xs, r=None): return list(_it.permutations(xs, r))
def combos(xs, r): return list(_it.combinations(xs, r))
def product(*xss, repeat=1): return list(_it.product(*xss, repeat=repeat))

def exit(code=0):
    _flush(); _sys.exit(code)
def fail(msg="fail"):
    raise TernError(msg)
