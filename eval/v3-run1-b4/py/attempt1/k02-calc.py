import sys
import re

TOK = re.compile(r'\s*(?:(\d+)|([a-z]+)|(.))')


class CalcError(Exception):
    pass


def tokenize(s):
    toks = []
    pos = 0
    s = s.rstrip()
    while pos < len(s):
        m = TOK.match(s, pos)
        if m is None:
            break
        pos = m.end()
        if m.group(1) is not None:
            toks.append(("num", int(m.group(1))))
        elif m.group(2) is not None:
            toks.append(("name", m.group(2)))
        else:
            c = m.group(3)
            if c in "+-*/%^()=":
                toks.append(("op", c))
            elif c.isspace():
                continue
            else:
                raise CalcError("syntax")
    return toks


class Parser:
    def __init__(self, toks):
        self.t = toks
        self.i = 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def is_op(self, ops):
        p = self.peek()
        return p is not None and p[0] == "op" and p[1] in ops

    def expr(self):
        e = self.term()
        while self.is_op("+-"):
            op = self.t[self.i][1]
            self.i += 1
            e = (op, e, self.term())
        return e

    def term(self):
        e = self.unary()
        while self.is_op("*/%"):
            op = self.t[self.i][1]
            self.i += 1
            e = (op, e, self.unary())
        return e

    def unary(self):
        if self.is_op("-"):
            self.i += 1
            return ("neg", self.unary())
        return self.power()

    def power(self):
        a = self.atom()
        if self.is_op("^"):
            self.i += 1
            return ("^", a, self.unary())
        return a

    def atom(self):
        p = self.peek()
        if p is None:
            raise CalcError("syntax")
        self.i += 1
        if p[0] == "num":
            return ("num", p[1])
        if p[0] == "name":
            if p[1] == "let":
                raise CalcError("syntax")
            return ("var", p[1])
        if p == ("op", "("):
            e = self.expr()
            if not self.is_op(")"):
                raise CalcError("syntax")
            self.i += 1
            return e
        raise CalcError("syntax")

    def parse_all(self):
        e = self.expr()
        if self.i != len(self.t):
            raise CalcError("syntax")
        return e


def evaluate(e, env):
    k = e[0]
    if k == "num":
        return e[1]
    if k == "var":
        if e[1] not in env:
            raise CalcError("undefined " + e[1])
        return env[e[1]]
    if k == "neg":
        return -evaluate(e[1], env)
    a = evaluate(e[1], env)
    b = evaluate(e[2], env)
    if k == "+":
        return a + b
    if k == "-":
        return a - b
    if k == "*":
        return a * b
    if k in "/%":
        if b == 0:
            raise CalcError("division by zero")
        return a // b if k == "/" else a % b
    if b < 0:
        raise CalcError("negative exponent")
    if b > 10000 and a not in (-1, 0, 1):
        raise CalcError("too big")
    return a ** b


def main():
    sys.setrecursionlimit(100000)
    if hasattr(sys, "set_int_max_str_digits"):
        sys.set_int_max_str_digits(0)
    env = {}
    out = []
    for line in sys.stdin.read().split("\n"):
        if line.strip() == "":
            continue
        try:
            toks = tokenize(line)
            if toks and toks[0] == ("name", "let"):
                if len(toks) < 3 or toks[1][0] != "name" or toks[1][1] == "let" or toks[2] != ("op", "="):
                    raise CalcError("syntax")
                tree = Parser(toks[3:]).parse_all()
                v = evaluate(tree, env)
                env[toks[1][1]] = v
                out.append("%s = %d" % (toks[1][1], v))
            else:
                tree = Parser(toks).parse_all()
                out.append(str(evaluate(tree, env)))
        except CalcError as ex:
            out.append("error: " + str(ex))
    sys.stdout.write("".join(x + "\n" for x in out))


main()
