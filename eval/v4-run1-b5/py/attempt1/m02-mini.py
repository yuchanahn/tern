import sys, re, threading

TOK = re.compile(r'\s*(?:(\d+)|([A-Za-z_][A-Za-z0-9_]*)|(<=|>=|==|!=|[-+*/%<>(),]))')


class RunError(Exception):
    def __init__(self, msg):
        self.msg = msg


class Return(Exception):
    def __init__(self, v):
        self.v = v


cur = [0]          # line of the statement being run
funcs = {}         # name -> (params, body)


def tokenize(s):
    toks = []
    pos = 0
    s = s.rstrip()
    while pos < len(s):
        m = TOK.match(s, pos)
        pos = m.end()
        if m.group(1) is not None:
            toks.append(('num', int(m.group(1))))
        elif m.group(2) is not None:
            w = m.group(2)
            toks.append(('op', w) if w in ('and', 'or') else ('name', w))
        else:
            toks.append(('op', m.group(3)))
    return toks


def tdiv(x, y):
    if y == 0:
        raise RunError('division by zero')
    q = abs(x) // abs(y)
    return q if (x < 0) == (y < 0) else -q


def tmod(x, y):
    return x - y * tdiv(x, y)


BINOPS = {
    '*': lambda x, y: x * y,
    '/': tdiv,
    '%': tmod,
    '+': lambda x, y: x + y,
    '-': lambda x, y: x - y,
    '<': lambda x, y: 1 if x < y else 0,
    '<=': lambda x, y: 1 if x <= y else 0,
    '>': lambda x, y: 1 if x > y else 0,
    '>=': lambda x, y: 1 if x >= y else 0,
    '==': lambda x, y: 1 if x == y else 0,
    '!=': lambda x, y: 1 if x != y else 0,
}

LEVELS = [('or',), ('and',), ('<', '<=', '>', '>=', '==', '!='), ('+', '-'), ('*', '/', '%')]


class ExprParser:
    def __init__(self, toks):
        self.t = toks
        self.i = 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else (None, None)

    def take(self):
        tok = self.t[self.i]
        self.i += 1
        return tok

    def parse(self):
        return self.level(0)

    def level(self, k):
        if k == len(LEVELS):
            return self.unary()
        left = self.level(k + 1)
        while True:
            kind, v = self.peek()
            if kind != 'op' or v not in LEVELS[k]:
                return left
            self.take()
            right = self.level(k + 1)
            left = self.make_bin(v, left, right)

    def make_bin(self, op, a, b):
        if op == 'and':
            return lambda env: 1 if a(env) != 0 and b(env) != 0 else 0
        if op == 'or':
            return lambda env: 1 if a(env) != 0 or b(env) != 0 else 0
        f = BINOPS[op]

        def run(env):
            x = a(env)
            return f(x, b(env))
        return run

    def unary(self):
        kind, v = self.peek()
        if kind == 'op' and v == '-':
            self.take()
            inner = self.unary()
            return lambda env: -inner(env)
        return self.atom()

    def atom(self):
        kind, v = self.take()
        if kind == 'num':
            return lambda env: v
        if kind == 'op' and v == '(':
            e = self.parse()
            self.take()  # ')'
            return e
        # name: variable or call
        if self.peek() == ('op', '('):
            self.take()
            args = []
            if self.peek() != ('op', ')'):
                while True:
                    args.append(self.parse())
                    if self.peek() == ('op', ','):
                        self.take()
                        continue
                    break
            self.take()  # ')'
            return make_call(v, args)
        name = v

        def var(env):
            try:
                return env[name]
            except KeyError:
                raise RunError('undefined variable ' + name)
        return var


def make_call(name, args):
    def call(env):
        fn = funcs.get(name)
        if fn is None:
            raise RunError('undefined function ' + name)
        vals = [a(env) for a in args]
        params, body = fn
        if len(vals) != len(params):
            raise RunError('%s expects %d arguments' % (name, len(params)))
        saved = cur[0]
        scope = dict(zip(params, vals))
        try:
            run_block(body, scope)
            result = 0
        except Return as r:
            result = r.v
        cur[0] = saved
        return result
    return call


def compile_expr(text):
    return ExprParser(tokenize(text)).parse()


out = []


def run_block(block, env):
    for st in block:
        st(env)


def make_let(line, name, e):
    def run(env):
        cur[0] = line
        env[name] = e(env)
    return run


def make_print(line, e):
    def run(env):
        cur[0] = line
        out.append(str(e(env)))
    return run


def make_if(line, c, body, other):
    def run(env):
        cur[0] = line
        if c(env) != 0:
            run_block(body, env)
        elif other is not None:
            run_block(other, env)
    return run


def make_while(line, c, body):
    def run(env):
        while True:
            cur[0] = line
            if c(env) == 0:
                break
            run_block(body, env)
    return run


def make_ret(line, e):
    def run(env):
        cur[0] = line
        raise Return(e(env))
    return run


def main():
    sys.set_int_max_str_digits(0)
    items = []
    for i, raw in enumerate(sys.stdin.read().split('\n'), 1):
        raw = raw.rstrip('\r')
        if raw.strip() == '':
            continue
        body = raw.lstrip(' ')
        items.append((i, (len(raw) - len(body)) // 2, body.rstrip()))

    def parse_block(pos, level):
        block = []
        while pos < len(items) and items[pos][1] == level:
            line, _, text = items[pos]
            word = text.split(None, 1)[0] if text.split() else ''
            if text.startswith('fn ') or word == 'fn':
                m = re.match(r'fn\s+([A-Za-z_][A-Za-z0-9_]*)\s*\((.*)\)\s*$', text)
                name = m.group(1)
                params = [p.strip() for p in m.group(2).split(',') if p.strip()]
                body, pos = parse_block(pos + 1, level + 1)
                funcs[name] = (params, body)
                continue
            if word == 'let':
                m = re.match(r'let\s+([A-Za-z_][A-Za-z0-9_]*)\s*=(.*)$', text)
                block.append(make_let(line, m.group(1), compile_expr(m.group(2))))
                pos += 1
            elif word == 'print':
                block.append(make_print(line, compile_expr(text[5:])))
                pos += 1
            elif word == 'ret':
                block.append(make_ret(line, compile_expr(text[3:])))
                pos += 1
            elif word == 'while':
                c = compile_expr(text[5:])
                body, pos = parse_block(pos + 1, level + 1)
                block.append(make_while(line, c, body))
            elif word == 'if':
                c = compile_expr(text[2:])
                body, pos = parse_block(pos + 1, level + 1)
                other = None
                if pos < len(items) and items[pos][1] == level and items[pos][2] == 'else':
                    other, pos = parse_block(pos + 1, level + 1)
                block.append(make_if(line, c, body, other))
            else:
                pos += 1  # not expected
        return block, pos

    top, _ = parse_block(0, 0)
    err = None
    try:
        run_block(top, {})
    except Return:
        pass
    except RunError as e:
        err = 'error line %d: %s' % (cur[0], e.msg)
    if err is not None:
        out.append(err)
    sys.stdout.write('\n'.join(out) + ('\n' if out else ''))


sys.setrecursionlimit(10 ** 7)
threading.stack_size(1 << 29)
t = threading.Thread(target=main)
t.start()
t.join()
