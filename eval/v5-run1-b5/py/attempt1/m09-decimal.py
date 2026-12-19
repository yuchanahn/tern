import sys
from fractions import Fraction

sys.setrecursionlimit(10000)
sys.set_int_max_str_digits(0)


class ParseError(Exception):
    pass


class DivZero(Exception):
    pass


def tokenize(s):
    toks = []
    i, n = 0, len(s)
    while i < n:
        c = s[i]
        if c == ' ':
            i += 1
        elif c in '+-*/()':
            toks.append(c)
            i += 1
        elif '0' <= c <= '9':
            j = i
            while j < n and '0' <= s[j] <= '9':
                j += 1
            int_part = s[i:j]
            frac = ''
            rep = ''
            if j < n and s[j] == '.':
                j += 1
                k = j
                while j < n and '0' <= s[j] <= '9':
                    j += 1
                frac = s[k:j]
                if j < n and s[j] == '(':
                    j += 1
                    k = j
                    while j < n and '0' <= s[j] <= '9':
                        j += 1
                    rep = s[k:j]
                    if not rep or j >= n or s[j] != ')':
                        raise ParseError()
                    j += 1
                elif not frac:
                    raise ParseError()
            value = Fraction(int(int_part + frac), 10 ** len(frac))
            if rep:
                value += Fraction(int(rep), 10 ** len(frac) * (10 ** len(rep) - 1))
            toks.append(value)
            i = j
        else:
            raise ParseError()
    return toks


def parse(s):
    toks = tokenize(s)
    pos = [0]

    def peek():
        return toks[pos[0]] if pos[0] < len(toks) else None

    def take():
        if pos[0] >= len(toks):
            raise ParseError()
        pos[0] += 1
        return toks[pos[0] - 1]

    def is_op(tok, ops):
        return isinstance(tok, str) and tok in ops

    def expr():
        node = term()
        while is_op(peek(), '+-'):
            node = (take(), node, term())
        return node

    def term():
        node = unary()
        while is_op(peek(), '*/'):
            node = (take(), node, unary())
        return node

    def unary():
        if is_op(peek(), '-'):
            take()
            return ('neg', unary())
        return atom()

    def atom():
        tok = take()
        if isinstance(tok, Fraction):
            return tok
        if tok == '(':
            node = expr()
            if take() != ')':
                raise ParseError()
            return node
        raise ParseError()

    tree = expr()
    if pos[0] != len(toks):
        raise ParseError()
    return tree


def evaluate(node):
    if isinstance(node, Fraction):
        return node
    if node[0] == 'neg':
        return -evaluate(node[1])
    op, a, b = node
    x = evaluate(a)
    y = evaluate(b)
    if op == '+':
        return x + y
    if op == '-':
        return x - y
    if op == '*':
        return x * y
    if y == 0:
        raise DivZero()
    return x / y


def render(v):
    neg = v < 0
    p, q = abs(v.numerator), v.denominator
    s = str(p // q)
    r = p % q
    if r:
        x = q
        e2 = e5 = 0
        while x % 2 == 0:
            x //= 2
            e2 += 1
        while x % 5 == 0:
            x //= 5
            e5 += 1
        digits = []
        for _ in range(max(e2, e5)):
            r *= 10
            digits.append(str(r // q))
            r %= q
        frac = ''.join(digits)
        if r:
            start = r
            rep = []
            while True:
                r *= 10
                rep.append(str(r // q))
                r %= q
                if r == start:
                    break
            frac += '(' + ''.join(rep) + ')'
        s += '.' + frac
    return ('-' if neg else '') + s


def solve(line):
    try:
        tree = parse(line)
    except ParseError:
        return 'error'
    try:
        return render(evaluate(tree))
    except DivZero:
        return 'undefined'


def main():
    lines = sys.stdin.read().split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    sys.stdout.write(''.join(solve(l) + '\n' for l in lines))


main()
