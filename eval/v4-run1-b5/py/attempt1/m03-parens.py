import sys, re

sys.setrecursionlimit(100000)

TOKEN = re.compile(r'[0-9]+|[a-z]+|[-+*/^()]')


class Bad(Exception):
    pass


def tokenize(line):
    toks = []
    i = 0
    n = len(line)
    while i < n:
        if line[i] == ' ':
            i += 1
            continue
        m = TOKEN.match(line, i)
        if not m:
            raise Bad()
        toks.append(m.group())
        i = m.end()
    return toks


def parse(line):
    toks = tokenize(line)
    pos = 0

    def peek():
        return toks[pos] if pos < len(toks) else None

    def take():
        nonlocal pos
        if pos >= len(toks):
            raise Bad()
        pos += 1
        return toks[pos - 1]

    def expr():
        node = term()
        while peek() in ('+', '-'):
            op = take()
            node = ('bin', op, node, term())
        return node

    def term():
        node = unary()
        while peek() in ('*', '/'):
            op = take()
            node = ('bin', op, node, unary())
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
            return ('bin', '^', base, unary())
        return base

    def atom():
        tok = take()
        if tok.isdigit():
            return ('leaf', str(int(tok)))
        if tok[0].isalpha():
            return ('leaf', tok)
        if tok == '(':
            node = expr()
            if take() != ')':
                raise Bad()
            return node
        raise Bad()

    tree = expr()
    if pos != len(toks):
        raise Bad()
    return tree


# precedence class of a node: 1 sum, 2 product, 3 unary, 4 power, 5 atom
def prec(node):
    if node[0] == 'leaf':
        return 5
    if node[0] == 'neg':
        return 3
    return {'+': 1, '-': 1, '*': 2, '/': 2, '^': 4}[node[1]]


def fmt(node, minimum):
    s = render(node)
    if prec(node) < minimum:
        return '(' + s + ')'
    return s


def render(node):
    if node[0] == 'leaf':
        return node[1]
    if node[0] == 'neg':
        return '-' + fmt(node[1], 3)
    op, a, b = node[1], node[2], node[3]
    if op == '^':
        return fmt(a, 5) + '^' + fmt(b, 3)
    if op in '+-':
        return fmt(a, 1) + ' ' + op + ' ' + fmt(b, 2)
    return fmt(a, 2) + ' ' + op + ' ' + fmt(b, 3)


def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    out = []
    for line in lines:
        try:
            out.append(render(parse(line)))
        except Bad:
            out.append('error')
    sys.stdout.write(''.join(s + '\n' for s in out))


main()
