import sys, re

sys.set_int_max_str_digits(0)
sys.setrecursionlimit(100000)

TOKEN = re.compile(r'[0-9]+|[a-z]+|[-+*/%^()=]')


class SyntaxFail(Exception):
    pass


class CalcError(Exception):
    def __init__(self, msg):
        self.msg = msg


def tokenize(s):
    toks = []
    i = 0
    while i < len(s):
        if s[i] == ' ':
            i += 1
            continue
        m = TOKEN.match(s, i)
        if not m:
            raise SyntaxFail()
        toks.append(m.group())
        i = m.end()
    return toks


def is_name(t):
    return t is not None and t.isalpha() and t != 'let'


def parse_expr(toks):
    pos = [0]

    def peek():
        return toks[pos[0]] if pos[0] < len(toks) else None

    def take():
        if pos[0] >= len(toks):
            raise SyntaxFail()
        pos[0] += 1
        return toks[pos[0] - 1]

    def expr():
        node = term()
        while peek() in ('+', '-'):
            node = (take(), node, term())
        return node

    def term():
        node = unary()
        while peek() in ('*', '/', '%'):
            node = (take(), node, unary())
        return node

    def unary():
        if peek() == '-':
            take()
            return ('neg', unary())
        return power()

    def power():
        base = atom()
        if peek() == '^':
            take()
            return ('^', base, unary())
        return base

    def atom():
        t = take()
        if t.isdigit():
            return ('num', int(t))
        if is_name(t):
            return ('var', t)
        if t == '(':
            node = expr()
            if take() != ')':
                raise SyntaxFail()
            return node
        raise SyntaxFail()

    node = expr()
    if pos[0] != len(toks):
        raise SyntaxFail()
    return node


def evaluate(node, env):
    kind = node[0]
    if kind == 'num':
        return node[1]
    if kind == 'var':
        if node[1] not in env:
            raise CalcError('undefined ' + node[1])
        return env[node[1]]
    if kind == 'neg':
        return -evaluate(node[1], env)
    a = evaluate(node[1], env)
    b = evaluate(node[2], env)
    if kind == '+':
        return a + b
    if kind == '-':
        return a - b
    if kind == '*':
        return a * b
    if kind in ('/', '%'):
        if b == 0:
            raise CalcError('division by zero')
        return a // b if kind == '/' else a % b
    # power
    if b < 0:
        raise CalcError('negative exponent')
    if b > 10000 and a not in (-1, 0, 1):
        raise CalcError('too big')
    if a in (0, 1):
        return a if b > 0 else 1
    if a == -1:
        return -1 if b % 2 else 1
    return a ** b


def main():
    env = {}
    out = []
    for line in sys.stdin.read().split('\n'):
        if not line.strip():
            continue
        try:
            toks = tokenize(line)
            target = None
            if toks and toks[0] == 'let':
                if len(toks) < 3 or not is_name(toks[1]) or toks[2] != '=':
                    raise SyntaxFail()
                target = toks[1]
                toks = toks[3:]
            if '=' in toks:
                raise SyntaxFail()
            tree = parse_expr(toks)
        except SyntaxFail:
            out.append('error: syntax')
            continue
        try:
            v = evaluate(tree, env)
        except CalcError as e:
            out.append('error: ' + e.msg)
            continue
        if target is None:
            out.append(str(v))
        else:
            env[target] = v
            out.append('%s = %d' % (target, v))
    sys.stdout.write(''.join(s + '\n' for s in out))


main()
