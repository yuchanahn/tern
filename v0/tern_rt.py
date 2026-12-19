"""Tern v0 runtime: builtins available to every Tern program."""
import sys, math, heapq, itertools, functools, re
import builtins as B
from collections import deque as _deque, defaultdict as _dd, Counter as _Counter

inf = math.inf
nil = None

class TernError(Exception):
    pass

def _fmt(v, top=False):
    if v is True: return "true"
    if v is False: return "false"
    if v is None: return "nil"
    if isinstance(v, float): return repr(v)
    if isinstance(v, B.str): return v if top else repr(v)
    if isinstance(v, (list, tuple, _deque, range)):
        if top: return " ".join(_fmt(x, True) if not isinstance(x, (list, tuple)) else _fmt(x) for x in v)
        return "[" + ", ".join(_fmt(x) for x in v) + "]"
    if isinstance(v, (set, frozenset)):
        return "{" + ", ".join(_fmt(x) for x in sorted(v, key=repr)) + "}"
    if isinstance(v, dict):
        return "{" + ", ".join(_fmt(k) + ": " + _fmt(x) for k, x in v.items()) + "}"
    return B.str(v)

_out = []
def print(*args, sep=" ", end="\n"):
    _out.append(sep.join(_fmt(a, True) for a in args) + end)
    if len(_out) > 4096: flush()
def flush():
    sys.stdout.write("".join(_out)); _out.clear(); sys.stdout.flush()

def str(v=""):
    return _fmt(v, True) if not isinstance(v, (list, tuple, dict, set)) else _fmt(v)
_pystr = B.str

def cat(*parts):
    return "".join(p if type(p) is _pystr else str(p) for p in parts)

# ---- parsing input ----
def ints(s): return [int(x) for x in re.findall(r"-?\d+", s)]
def nums(s): return [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?", s)]
def lines(s):
    ls = s.split("\n")
    while ls and ls[-1].strip() == "": ls.pop()
    return [l.rstrip("\r") for l in ls]
def words(s): return s.split()
def split(s, sep=None): return s.split(sep)
def join(xs, sep=""): return sep.join(x if type(x) is _pystr else str(x) for x in xs)
def chars(s): return list(s)

# ---- conversions ----
int = int; float = float; bool = bool; list = list; set = set; tuple = tuple; dict = dict
def num(s):
    try: return int(s)
    except ValueError: return float(s)

# ---- collections ----
len = len; range = range; abs = abs; round = round; pow = pow; ord = ord; chr = chr; bin = bin; zip = zip
def sum(xs, init=0):
    t = init
    for x in xs: t = t + x
    return t
def prod(xs):
    t = 1
    for x in xs: t *= x
    return t
_max = max; _min = min
def max(*a, key=None):
    if len(a) == 1: a = a[0]
    return _max(a, key=key) if key else _max(a)
def min(*a, key=None):
    if len(a) == 1: a = a[0]
    return _min(a, key=key) if key else _min(a)
def maxby(xs, f): return _max(xs, key=f)
def minby(xs, f): return _min(xs, key=f)
def argmax(xs): return _max(range(len(xs)), key=lambda i: xs[i])
def argmin(xs): return _min(range(len(xs)), key=lambda i: xs[i])
def sort(xs, f=None, desc=False): return sorted(xs, key=f, reverse=desc)
def rev(xs): return xs[::-1] if isinstance(xs, (list, str, tuple)) else list(xs)[::-1]
def map(xs, f): return [f(x) for x in xs]
def filter(xs, f): return [x for x in xs if f(x)]
def fold(xs, init, f):
    acc = init
    for x in xs: acc = f(acc, x)
    return acc
def scan(xs, init, f):
    acc = init; out = [acc]
    for x in xs: acc = f(acc, x); out.append(acc)
    return out
_any = any; _all = all
def any(xs, f=None): return _any(f(x) for x in xs) if f else _any(xs)
def all(xs, f=None): return _all(f(x) for x in xs) if f else _all(xs)
def count(xs, x):
    if callable(x): return B.sum(1 for y in xs if x(y))
    return xs.count(x) if hasattr(xs, "count") else B.sum(1 for y in xs if y == x)
def enum(xs, start=0): return list(enumerate(xs, start))
def keys(d): return list(d.keys())
def vals(d): return list(d.values())
def items(d): return list(d.items())
def group(xs, f):
    g = {}
    for x in xs: g.setdefault(f(x), []).append(x)
    return g
def tally(xs): return dict(_Counter(xs))
def uniq(xs): return list(dict.fromkeys(xs))
def has(c, x): return x in c
def push(xs, *vs):
    for v in vs: xs.append(v)
    return xs
def pop(xs, i=-1): return xs.pop(i)
def first(xs): return xs[0]
def last(xs): return xs[-1]
def take(xs, n): return list(xs)[:n]
def drop(xs, n): return list(xs)[n:]
def flat(xs): return [y for x in xs for y in x]
def chunks(xs, n): return [xs[i:i + n] for i in range(0, len(xs), n)]
def window(xs, n): return [xs[i:i + n] for i in range(len(xs) - n + 1)]
def pairs(xs): return [(xs[i], xs[i + 1]) for i in range(len(xs) - 1)]
def idx(xs, x):
    try: return xs.index(x)
    except ValueError: return -1
def grid(r, c, v=0):
    import copy
    return [[copy.copy(v) if isinstance(v, (list, dict, set)) else v for _ in range(c)] for _ in range(r)]
def fill(n, v=0):
    import copy
    return [copy.copy(v) if isinstance(v, (list, dict, set)) else v for _ in range(n)]

# ---- math ----
gcd = math.gcd; lcm = math.lcm; sqrt = math.sqrt; isqrt = math.isqrt; floor = math.floor; ceil = math.ceil
log = math.log; sin = math.sin; cos = math.cos; pi = math.pi
def sign(x): return (x > 0) - (x < 0)

# ---- strings ----
def upper(s): return s.upper()
def lower(s): return s.lower()
def strip(s, c=None): return s.strip(c)
def replace(s, a, b): return s.replace(a, b)
def starts(s, p): return s.startswith(p)
def ends(s, p): return s.endswith(p)
def find(s, sub): return s.find(sub)
def isdigit(s): return s.isdigit()
def isalpha(s): return s.isalpha()
def isspace(s): return s.isspace()
def isupper(s): return s.isupper()
def islower(s): return s.islower()
def pad(s, n, c=" "): s = str(s); return s.rjust(n, c) if n >= 0 else s.ljust(-n, c)

# ---- structures ----
def heap(xs=None):
    h = list(xs or []); heapq.heapify(h); return h
def hpush(h, x): heapq.heappush(h, x); return h
def hpop(h): return heapq.heappop(h)
def hpeek(h): return h[0]
def deque(xs=()): return _deque(xs)
def popleft(q): return q.popleft()
def pushleft(q, x): q.appendleft(x); return q
def dd(default=0):
    import copy
    if callable(default): return _dd(default)
    return _dd(lambda: copy.copy(default))

# ---- itertools ----
def perms(xs, r=None): return list(itertools.permutations(xs, r))
def combos(xs, r): return list(itertools.combinations(xs, r))
def product(*xss, repeat=1): return list(itertools.product(*xss, repeat=repeat))

def exit(code=0):
    flush(); sys.exit(code)

def fail(msg="fail"):
    raise TernError(msg)
