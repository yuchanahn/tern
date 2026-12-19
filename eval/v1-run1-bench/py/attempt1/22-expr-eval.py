import re
import sys

TOK = re.compile(r'\d+|[-+*/()]')


def evaluate(s):
    toks = TOK.findall(s)
    pos = [0]

    def peek():
        return toks[pos[0]] if pos[0] < len(toks) else None

    def take():
        t = toks[pos[0]]
        pos[0] += 1
        return t

    def expr():
        v = term()
        while peek() in ('+', '-'):
            op = take()
            r = term()
            v = v + r if op == '+' else v - r
        return v

    def term():
        v = unary()
        while peek() in ('*', '/'):
            op = take()
            r = unary()
            if op == '*':
                v = v * r
            else:
                q = abs(v) // abs(r)
                v = -q if (v < 0) != (r < 0) else q
        return v

    def unary():
        if peek() == '-':
            take()
            return -unary()
        return primary()

    def primary():
        t = take()
        if t == '(':
            v = expr()
            take()  # ')'
            return v
        return int(t)

    return expr()


lines = sys.stdin.read().split('\n')
n = int(lines[0])
print('\n'.join(str(evaluate(lines[i])) for i in range(1, n + 1)))
