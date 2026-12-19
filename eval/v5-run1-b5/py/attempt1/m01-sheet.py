import sys, re

sys.setrecursionlimit(1000000)
sys.set_int_max_str_digits(0)

COLS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
CELL_RE = re.compile(r'[A-Z][1-9][0-9]?\Z')
TOK_RE = re.compile(r'\s*(?:(\d+)|([A-Za-z_][A-Za-z0-9_]*)|(\S))')


class SyntaxErr(Exception):
    pass


class EvalErr(Exception):
    def __init__(self, code):
        self.code = code


def tokenize(s):
    toks = []
    pos = 0
    while pos < len(s):
        m = TOK_RE.match(s, pos)
        if not m:
            break  # only trailing whitespace remains
        pos = m.end()
        if m.group(1) is not None:
            toks.append(('num', int(m.group(1))))
        elif m.group(2) is not None:
            toks.append(('id', m.group(2)))
        else:
            toks.append(('op', m.group(3)))
    return toks


class Parser:
    def __init__(self, toks):
        self.t = toks
        self.i = 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else (None, None)

    def take(self):
        if self.i >= len(self.t):
            raise SyntaxErr()
        tok = self.t[self.i]
        self.i += 1
        return tok

    def expect_op(self, c):
        tok = self.take()
        if tok != ('op', c):
            raise SyntaxErr()

    def cell(self):
        kind, v = self.take()
        if kind != 'id' or not CELL_RE.match(v):
            raise SyntaxErr()
        return v

    def expr(self):
        node = self.term()
        while self.peek() in (('op', '+'), ('op', '-')):
            op = self.take()[1]
            node = ('bin', op, node, self.term())
        return node

    def term(self):
        node = self.unary()
        while self.peek() in (('op', '*'), ('op', '/')):
            op = self.take()[1]
            node = ('bin', op, node, self.unary())
        return node

    def unary(self):
        if self.peek() == ('op', '-'):
            self.take()
            return ('neg', self.unary())
        return self.atom()

    def atom(self):
        kind, v = self.take()
        if kind == 'num':
            return ('num', v)
        if kind == 'op' and v == '(':
            node = self.expr()
            self.expect_op(')')
            return node
        if kind == 'id':
            if v in ('SUM', 'MIN', 'MAX'):
                self.expect_op('(')
                a = self.cell()
                self.expect_op(':')
                b = self.cell()
                self.expect_op(')')
                ca, cb = COLS.index(a[0]), COLS.index(b[0])
                ra, rb = int(a[1:]), int(b[1:])
                return ('rng', v, min(ca, cb), max(ca, cb), min(ra, rb), max(ra, rb))
            if CELL_RE.match(v):
                return ('cell', v)
        raise SyntaxErr()


def parse(text):
    p = Parser(tokenize(text))
    node = p.expr()
    if p.i != len(p.t):
        raise SyntaxErr()
    return node


def main():
    defs = {}
    for line in sys.stdin.read().split('\n'):
        if not line.strip():
            continue
        name, _, expr = line.partition('=')
        defs[name.strip()] = expr

    trees = {}
    for name, expr in defs.items():
        try:
            trees[name] = parse(expr)
        except SyntaxErr:
            trees[name] = None

    range_cache = {}

    def range_cells(c1, c2, r1, r2):
        key = (c1, c2, r1, r2)
        if key not in range_cache:
            out = []
            for r in range(r1, r2 + 1):
                for c in range(c1, c2 + 1):
                    nm = COLS[c] + str(r)
                    if nm in defs:
                        out.append(nm)
            range_cache[key] = out
        return range_cache[key]

    def collect(node, out):
        stack = [node]
        while stack:
            n = stack.pop()
            if n[0] == 'cell':
                if n[1] in defs:
                    out.append(n[1])
            elif n[0] == 'rng':
                out.extend(range_cells(n[2], n[3], n[4], n[5]))
            elif n[0] == 'neg':
                stack.append(n[1])
            elif n[0] == 'bin':
                stack.append(n[2])
                stack.append(n[3])

    graph = {}
    for name in defs:
        out = []
        if trees[name] is not None:
            collect(trees[name], out)
        graph[name] = out

    # iterative Tarjan
    index = {}
    low = {}
    onstack = set()
    st = []
    on_cycle = set()
    counter = 0
    for root in defs:
        if root in index:
            continue
        work = [(root, 0)]
        while work:
            v, i = work.pop()
            if i == 0:
                index[v] = low[v] = counter
                counter += 1
                st.append(v)
                onstack.add(v)
            recurse = False
            nbrs = graph[v]
            while i < len(nbrs):
                w = nbrs[i]
                i += 1
                if w not in index:
                    work.append((v, i))
                    work.append((w, 0))
                    recurse = True
                    break
                elif w in onstack:
                    low[v] = min(low[v], index[w])
            if recurse:
                continue
            if low[v] == index[v]:
                comp = []
                while True:
                    w = st.pop()
                    onstack.discard(w)
                    comp.append(w)
                    if w == v:
                        break
                if len(comp) > 1 or v in graph[v]:
                    on_cycle.update(comp)
            if work:
                parent = work[-1][0]
                low[parent] = min(low[parent], low[v])

    result = {}
    for name in defs:
        if trees[name] is None:
            result[name] = ('err', '#SYNTAX')
        elif name in on_cycle:
            result[name] = ('err', '#CYCLE')

    def value(name):
        if name not in defs:
            return 0
        if name not in result:
            try:
                result[name] = ('ok', evaluate(trees[name]))
            except EvalErr as e:
                result[name] = ('err', e.code)
        r = result[name]
        if r[0] == 'err':
            raise EvalErr(r[1])
        return r[1]

    def evaluate(n):
        kind = n[0]
        if kind == 'num':
            return n[1]
        if kind == 'cell':
            return value(n[1])
        if kind == 'neg':
            return -evaluate(n[1])
        if kind == 'bin':
            a = evaluate(n[2])
            b = evaluate(n[3])
            op = n[1]
            if op == '+':
                return a + b
            if op == '-':
                return a - b
            if op == '*':
                return a * b
            if b == 0:
                raise EvalErr('#DIV0')
            q = abs(a) // abs(b)
            return -q if (a < 0) != (b < 0) else q
        vals = [value(c) for c in range_cells(n[2], n[3], n[4], n[5])]
        if not vals:
            return 0
        if n[1] == 'SUM':
            return sum(vals)
        if n[1] == 'MIN':
            return min(vals)
        return max(vals)

    out = []
    for name in sorted(defs, key=lambda c: (c[0], int(c[1:]))):
        try:
            v = value(name)
        except EvalErr as e:
            v = e.code
        out.append('%s %s' % (name, v))
    sys.stdout.write('\n'.join(out) + ('\n' if out else ''))


main()
