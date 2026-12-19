import sys

sys.setrecursionlimit(100000)


def tokenize(s):
    toks = []
    i = 0
    while i < len(s):
        ch = s[i]
        if ch.isdigit():
            j = i
            while j < len(s) and s[j].isdigit():
                j += 1
            toks.append(int(s[i:j]))
            i = j
        else:
            if not ch.isspace():
                toks.append(ch)
            i += 1
    return toks


def tdiv(a, b):
    q = abs(a) // abs(b)
    return q if (a < 0) == (b < 0) else -q


def evaluate(s):
    toks = tokenize(s)
    pos = 0

    def peek():
        return toks[pos] if pos < len(toks) else None

    def advance():
        nonlocal pos
        t = toks[pos]
        pos += 1
        return t

    def expr():
        v = term()
        while peek() in ("+", "-"):
            op = advance()
            r = term()
            v = v + r if op == "+" else v - r
        return v

    def term():
        v = factor()
        while peek() in ("*", "/"):
            op = advance()
            r = factor()
            v = v * r if op == "*" else tdiv(v, r)
        return v

    def factor():
        t = advance()
        if t == "-":
            return -factor()
        if t == "(":
            v = expr()
            advance()  # ')'
            return v
        return t

    return expr()


lines = sys.stdin.read().split("\n")
n = int(lines[0])
out = [str(evaluate(lines[i])) for i in range(1, n + 1)]
if out:
    sys.stdout.write("\n".join(out) + "\n")
