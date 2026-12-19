import sys

sys.setrecursionlimit(1000000)

H = 1 << 63
M = 1 << 64


class Err(Exception):
    pass


def wrap(x):
    return (x + H) % M - H


def toks(s):
    r = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == " ":
            i += 1
        elif c in "0123456789":
            j = i
            while j < n and s[j] in "0123456789":
                j += 1
            v = int(s[i:j])
            r.append(("bad",) if v > H - 1 else ("num", v))
            i = j
        elif c in "+-*/%()":
            r.append((c,))
            i += 1
        else:
            r.append(("bad",))
            i += 1
    r.append(("end",))
    return r


def evaluate(t):
    pos = [0]

    def peek():
        return t[pos[0]][0]

    def factor():
        k = peek()
        if k == "num":
            pos[0] += 1
            return t[pos[0] - 1][1]
        if k == "-":
            pos[0] += 1
            return wrap(-factor())
        if k == "(":
            pos[0] += 1
            v = expr()
            if peek() != ")":
                raise Err("syntax")
            pos[0] += 1
            return v
        raise Err("syntax")

    def term():
        v = factor()
        while peek() in ("*", "/", "%"):
            op = peek()
            pos[0] += 1
            w = factor()
            if op == "*":
                v = wrap(v * w)
                continue
            if w == 0:
                raise Err("division by zero")
            q = abs(v) // abs(w)
            if (v < 0) != (w < 0):
                q = -q
            v = wrap(q) if op == "/" else wrap(v - q * w)
        return v

    def expr():
        v = term()
        while peek() in ("+", "-"):
            op = peek()
            pos[0] += 1
            w = term()
            v = wrap(v + w if op == "+" else v - w)
        return v

    v = expr()
    if peek() != "end":
        raise Err("syntax")
    return v


def main():
    out = []
    for ln in sys.stdin.read().split("\n"):
        if ln == "":
            continue
        try:
            out.append(str(evaluate(toks(ln))))
        except Err as e:
            out.append(f"error: {e}")
    if out:
        print("\n".join(out))


import threading

threading.stack_size(512 * 1024 * 1024)
th = threading.Thread(target=main)
th.start()
th.join()
