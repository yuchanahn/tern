import sys
import re

MAX = (1 << 63) - 1
TOKEN = re.compile(r'[0-9]+|\S')


class Err(Exception):
    pass


def wrap(v):
    return (v + (1 << 63)) % (1 << 64) - (1 << 63)


def evaluate(line):
    toks = TOKEN.findall(line)
    pos = 0

    def peek():
        return toks[pos] if pos < len(toks) else None

    def expr():
        nonlocal pos
        v = term()
        while peek() in ("+", "-"):
            op = toks[pos]
            pos += 1
            r = term()
            v = wrap(v + r if op == "+" else v - r)
        return v

    def term():
        nonlocal pos
        v = factor()
        while peek() in ("*", "/", "%"):
            op = toks[pos]
            pos += 1
            r = factor()
            if op == "*":
                v = wrap(v * r)
            else:
                if r == 0:
                    raise Err("division by zero")
                q = abs(v) // abs(r)
                if (v < 0) != (r < 0):
                    q = -q
                v = wrap(q) if op == "/" else wrap(v - r * q)
        return v

    def factor():
        nonlocal pos
        t = peek()
        if t is None:
            raise Err("syntax")
        pos += 1
        if t == "-":
            return wrap(-factor())
        if t == "(":
            v = expr()
            if peek() != ")":
                raise Err("syntax")
            pos += 1
            return v
        if t.isdigit() and t.isascii():
            v = int(t)
            if v > MAX:
                raise Err("syntax")
            return v
        raise Err("syntax")

    v = expr()
    if pos != len(toks):
        raise Err("syntax")
    return str(v)


def main():
    sys.setrecursionlimit(100000)
    out = []
    for line in sys.stdin.read().split("\n"):
        if not line.strip():
            continue
        try:
            out.append(evaluate(line))
        except Err as e:
            out.append("error: " + str(e))
    sys.stdout.write("".join(x + "\n" for x in out))


main()
