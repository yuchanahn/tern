#!/usr/bin/env python3
"""Tern v1: lexer -> parser (AST) -> Python code generation -> exec.
Usage: python3 tern.py prog.tn < input      (add --py to dump generated Python)"""
import sys, os, keyword, threading, traceback

KEYWORDS = {"if", "elif", "else", "for", "in", "while", "ret", "break", "next",
            "and", "or", "not", "true", "false", "nil", "memo"}
OPS = ["..=", "**=", "//=", "..", "=>", "|>", "==", "!=", "<=", ">=", "+=", "-=", "*=", "/=",
       "%=", "//", "**", "<<", ">>", "+", "-", "*", "/", "%", "<", ">", "=", "(", ")", "[",
       "]", "{", "}", ",", ":", ".", "?", "&", "|", "^", "~", ";"]
AUG = {"+=", "-=", "*=", "/=", "%=", "//=", "**="}
PURE = {"sort", "rev", "map", "filter", "uniq", "flat", "take", "drop", "tally", "group", "runs",
        "fold", "scan", "enum", "chunks", "window", "pairs", "join", "first", "last", "str"}


class TernSyntaxError(Exception):
    def __init__(self, msg, line):
        super().__init__(msg); self.msg = msg; self.line = line


class Tok:
    __slots__ = ("k", "v", "line")
    def __init__(self, k, v, line): self.k, self.v, self.line = k, v, line
    def __repr__(self): return f"{self.k}:{self.v!r}@{self.line}"


# ------------------------------------------------------------------ lexer
def lex(src):
    toks = []; indents = [0]; depth = 0; opened = []; i = 0; line = 1; n = len(src); bol = True
    while i < n:
        if bol and depth == 0:
            j = i; col = 0
            while j < n and src[j] in " \t":
                col += 4 if src[j] == "\t" else 1; j += 1
            if j >= n: break
            if src[j] in "\r\n" or src[j] == "#":
                while j < n and src[j] != "\n": j += 1
                i = j + 1; line += 1; continue
            if col > indents[-1]:
                indents.append(col); toks.append(Tok("INDENT", col, line))
            while col < indents[-1]:
                indents.pop(); toks.append(Tok("DEDENT", col, line))
            if col != indents[-1]:
                raise TernSyntaxError("inconsistent indentation", line)
            i = j; bol = False
        c = src[i]
        if c == "\n":
            if depth == 0 and toks and toks[-1].k != "NL": toks.append(Tok("NL", "", line))
            line += 1; i += 1; bol = True; continue
        if c in " \t\r": i += 1; continue
        if c == "\\" and i + 1 < n and src[i + 1] == "\n": i += 2; line += 1; continue
        if c == "#":
            while i < n and src[i] != "\n": i += 1
            continue
        if c.isdigit():
            j = i
            while j < n and (src[j].isdigit() or src[j] == "_"): j += 1
            isf = False
            if j + 1 < n and src[j] == "." and src[j + 1].isdigit():
                isf = True; j += 1
                while j < n and (src[j].isdigit() or src[j] == "_"): j += 1
            if j < n and src[j] in "eE" and (j + 1 < n and (src[j + 1].isdigit() or src[j + 1] in "+-")):
                isf = True; j += 2
                while j < n and src[j].isdigit(): j += 1
            txt = src[i:j].replace("_", "")
            toks.append(Tok("NUM", float(txt) if isf else int(txt), line)); i = j; continue
        if c.isalpha() or c == "_":
            j = i
            while j < n and (src[j].isalnum() or src[j] == "_"): j += 1
            w = src[i:j]
            toks.append(Tok("KW" if w in KEYWORDS else "ID", w, line)); i = j; continue
        if c in "\"'":
            parts, i, line = lex_string(src, i, line)
            toks.append(Tok("STR", parts, line)); continue
        for op in OPS:
            if src.startswith(op, i):
                if op in "([{": depth += 1; opened.append((op, line))
                elif op in ")]}":
                    if not opened: raise TernSyntaxError(f"unmatched {op!r}", line)
                    o, ol = opened.pop()
                    if "([{".index(o) != ")]}".index(op):
                        raise TernSyntaxError(f"{op!r} does not match {o!r} opened on line {ol}", line)
                    depth -= 1
                toks.append(Tok("OP", op, line)); i += len(op); break
        else:
            raise TernSyntaxError(f"unexpected character {c!r}", line)
    if opened: raise TernSyntaxError(f"{opened[-1][0]!r} opened here is never closed", opened[-1][1])
    if toks and toks[-1].k != "NL": toks.append(Tok("NL", "", line))
    while len(indents) > 1: indents.pop(); toks.append(Tok("DEDENT", 0, line))
    toks.append(Tok("EOF", "", line))
    return toks


ESC = {"n": "\n", "t": "\t", "\\": "\\", '"': '"', "'": "'", "{": "{", "}": "}", "0": "\0", "r": "\r"}

def split_spec(src):
    """'{expr:spec}' -> (expr, spec). With a top-level '?', the spec colon is the one after the ternary's colons."""
    d = 0; q = None; colons = []; nq = 0; i = 0
    while i < len(src):
        c = src[i]
        if q:
            if c == "\\": i += 1
            elif c == q: q = None
        elif c in "\"'": q = c
        elif c in "([{": d += 1
        elif c in ")]}": d -= 1
        elif d == 0 and c == "?": nq += 1
        elif d == 0 and c == ":": colons.append(i)
        i += 1
    if len(colons) > nq:
        k = colons[0] if nq == 0 else colons[-1]
        return src[:k], src[k + 1:]
    return src, None


def lex_string(src, i, line):
    q = src[i]; i += 1; parts = []; buf = []; start = line
    while True:
        if i >= len(src): raise TernSyntaxError("unterminated string", start)
        c = src[i]
        if c == q: i += 1; break
        if c == "\n": raise TernSyntaxError("newline in string (use \\n)", line)
        if c == "\\":
            e = src[i + 1] if i + 1 < len(src) else ""
            buf.append(ESC.get(e, "\\" + e)); i += 2; continue
        if c == "{":
            if buf: parts.append(("s", "".join(buf))); buf = []
            j = i + 1; d = 1
            while j < len(src) and d:
                if src[j] == "{": d += 1
                elif src[j] == "}": d -= 1
                elif src[j] == "\n": raise TernSyntaxError("unclosed { in string", line)
                j += 1
            if d: raise TernSyntaxError("unclosed { in string", line)
            parts.append(("e", src[i + 1:j - 1], line)); i = j; continue
        buf.append(c); i += 1
    if buf or not parts: parts.append(("s", "".join(buf)))
    return parts, i, line


# ------------------------------------------------------------------ parser
class Parser:
    def __init__(self, toks): self.t = toks; self.p = 0

    def peek(self, o=0): return self.t[min(self.p + o, len(self.t) - 1)]
    def at(self, k, v=None, o=0):
        t = self.peek(o); return t.k == k and (v is None or t.v == v)
    def atop(self, v, o=0): return self.at("OP", v, o)
    def atkw(self, v, o=0): return self.at("KW", v, o)
    def next(self): t = self.t[self.p]; self.p += 1; return t
    def err(self, msg, t=None):
        t = t or self.peek()
        what = {"NL": "end of line", "EOF": "end of file", "INDENT": "indent", "DEDENT": "dedent"}.get(t.k, repr(t.v))
        raise TernSyntaxError(f"{msg} (found {what})", t.line)
    def expect(self, k, v=None):
        if not self.at(k, v): self.err(f"expected {v or k}")
        return self.next()

    # ---- statements
    def program(self):
        body = []
        while not self.at("EOF"):
            if self.at("NL") or self.atop(";"): self.next(); continue
            body.append(self.statement())
        return body

    def block(self):
        """after a header: ':'? then NL INDENT stmts DEDENT, or one simple statement on the line"""
        if self.atop(":"): self.next()
        if self.at("NL"):
            self.next()
            if not self.at("INDENT"): self.err("expected an indented block")
            self.next(); body = []
            while not self.at("DEDENT") and not self.at("EOF"):
                if self.at("NL"): self.next(); continue
                body.append(self.statement())
            if self.at("DEDENT"): self.next()
            return body
        return [self.simple_statement()]

    def is_def(self):
        if not (self.at("ID") and self.atop("(", 1)): return False
        d = 0; j = self.p + 1
        while j < len(self.t):
            t = self.t[j]
            if t.k == "OP" and t.v in "([{": d += 1
            elif t.k == "OP" and t.v in ")]}":
                d -= 1
                if d == 0: break
            elif t.k in ("NL", "EOF"): return False
            j += 1
        nt = self.t[j + 1] if j + 1 < len(self.t) else None
        return nt is not None and nt.k == "OP" and nt.v == "="

    def statement(self):
        t = self.peek()
        if self.atkw("memo"):
            self.next()
            if not self.is_def(): self.err("memo must be followed by a function definition")
            return self.funcdef(True)
        if self.is_def(): return self.funcdef(False)
        if self.atkw("if"): return self.ifstmt()
        if self.atkw("for"):
            self.next(); tgt = self.target_list(); self.expect("KW", "in")
            it = self.expr(); return ("for", tgt, it, self.block(), t.line)
        if self.atkw("while"):
            self.next(); c = self.expr(); return ("while", c, self.block(), t.line)
        s = self.simple_statement()
        return s

    def end_simple(self):
        if self.atop(";"): self.next(); return
        if self.at("NL"): self.next(); return
        if self.at("DEDENT") or self.at("EOF"): return
        self.err("expected end of statement")

    def simple_statement(self):
        t = self.peek()
        if self.atkw("ret"):
            self.next()
            e = None if self.at("NL") or self.atop(";") or self.at("DEDENT") else self.exprlist()
            self.end_simple(); return ("ret", e, t.line)
        if self.atkw("break"): self.next(); self.end_simple(); return ("break", t.line)
        if self.atkw("next"): self.next(); self.end_simple(); return ("next", t.line)
        if self.atkw("if"):  # allow `if c: stmt` inside single-line contexts
            return self.ifstmt()
        e = self.exprlist()
        if self.atop("="):
            targets = [e]
            while self.atop("="):
                self.next(); targets.append(self.exprlist())
            val = targets.pop()
            for tg in targets: self.check_target(tg, t.line)
            self.end_simple(); return ("assign", targets, val, t.line)
        if self.at("OP") and self.peek().v in AUG:
            op = self.next().v; self.check_target(e, t.line)
            v = self.exprlist(); self.end_simple(); return ("aug", e, op, v, t.line)
        self.end_simple(); return ("expr", e, t.line)

    def check_target(self, e, line):
        k = e[0]
        if k in ("name", "index", "slice", "attr"): return
        if k == "ufcs" and not e[5]: return
        if k in ("tuple", "list"):
            for x in e[1]: self.check_target(x, line)
            return
        raise TernSyntaxError("cannot assign to this expression", line)

    def ifstmt(self):
        t = self.next(); arms = [(self.expr(), self.block())]; els = None
        while self.at("NL") and (self.atkw("elif", 1) or self.atkw("else", 1)): self.next()
        while self.atkw("elif"):
            self.next(); arms.append((self.expr(), self.block()))
            while self.at("NL") and (self.atkw("elif", 1) or self.atkw("else", 1)): self.next()
        if self.atkw("else"):
            self.next(); els = self.block()
        return ("if", arms, els, t.line)

    def funcdef(self, memo):
        t = self.next(); name = t.v; self.expect("OP", "("); params = []
        while not self.atop(")"):
            pn = self.expect("ID").v; dflt = None
            if self.atop("="): self.next(); dflt = self.expr()
            params.append((pn, dflt))
            if not self.atop(")"): self.expect("OP", ",")
        self.next(); self.expect("OP", "=")
        if self.at("NL"):
            body = self.block()
        else:
            e = self.exprlist(); self.end_simple(); body = [("expr", e, t.line)]
        return ("def", name, params, body, memo, t.line)

    def target_list(self):
        items = [self.target()]
        while self.atop(","):
            self.next(); items.append(self.target())
        return items[0] if len(items) == 1 else ("tuple", items)

    def target(self):
        if self.atop("("):
            self.next(); tl = self.target_list(); self.expect("OP", ")"); return tl
        return self.postfix()

    # ---- expressions
    def exprlist(self):
        e = self.expr()
        if self.atop(","):
            items = [e]
            while self.atop(","):
                self.next()
                if self.at("NL") or self.atop("=") or self.atop(")"): break
                items.append(self.expr())
            return ("tuple", items)
        return e

    def is_lambda(self):
        if self.at("ID") and self.atop("=>", 1): return True
        if self.atop("("):
            d = 0; j = self.p
            while j < len(self.t):
                t = self.t[j]
                if t.k == "OP" and t.v in "([{": d += 1
                elif t.k == "OP" and t.v in ")]}":
                    d -= 1
                    if d == 0: break
                j += 1
            return j + 1 < len(self.t) and self.t[j + 1].k == "OP" and self.t[j + 1].v == "=>"
        return False

    def expr(self):
        if self.is_lambda():
            if self.at("ID"): params = [self.next().v]
            else:
                self.next(); params = []
                while not self.atop(")"):
                    params.append(self.expect("ID").v)
                    if not self.atop(")"): self.expect("OP", ",")
                self.next()
            self.expect("OP", "=>"); return ("lambda", params, self.expr())
        c = self.pipe()
        if self.atop("?"):
            self.next(); a = self.expr(); self.expect("OP", ":"); b = self.expr()
            return ("tern", c, a, b)
        return c

    def pipe(self):
        e = self.orx()
        while self.atop("|>"):
            self.next(); f = self.postfix()
            if f[0] == "call": e = ("call", f[1], [e] + f[2], f[3])
            elif f[0] == "name": e = ("pipecall", f[1], e)
            else: e = ("call", f, [e], [])
        return e

    def orx(self):
        e = self.andx()
        while self.atkw("or"): self.next(); e = ("or", e, self.andx())
        return e

    def andx(self):
        e = self.notx()
        while self.atkw("and"): self.next(); e = ("and", e, self.notx())
        return e

    def notx(self):
        if self.atkw("not"): self.next(); return ("not", self.notx())
        return self.cmp()

    def cmp(self):
        e = self.rng(); ops = []; xs = [e]
        while True:
            if self.at("OP") and self.peek().v in ("==", "!=", "<", ">", "<=", ">="): op = self.next().v
            elif self.atkw("in"): self.next(); op = "in"
            elif self.atkw("not") and self.atkw("in", 1): self.next(); self.next(); op = "not in"
            else: break
            ops.append(op); xs.append(self.rng())
        return ("cmp", ops, xs) if ops else e

    def rng(self):
        a = self.bitor()
        if self.atop("..") or self.atop("..="):
            inc = self.next().v == "..="; b = self.bitor(); return ("range", a, b, inc)
        return a

    def binlevel(self, ops, sub):
        e = sub()
        while self.at("OP") and self.peek().v in ops:
            op = self.next().v; e = ("bin", op, e, sub())
        return e
    def bitor(self): return self.binlevel(("|",), self.bitxor)
    def bitxor(self): return self.binlevel(("^",), self.bitand)
    def bitand(self): return self.binlevel(("&",), self.shift)
    def shift(self): return self.binlevel(("<<", ">>"), self.arith)
    def arith(self): return self.binlevel(("+", "-"), self.term)
    def term(self): return self.binlevel(("*", "/", "//", "%"), self.unary)

    def unary(self):
        if self.atop("-"): self.next(); return ("un", "-", self.unary())
        if self.atop("+"): self.next(); return self.unary()
        if self.atop("~"): self.next(); return ("un", "~", self.unary())
        return self.power()

    def power(self):
        e = self.postfix()
        if self.atop("**"): self.next(); return ("bin", "**", e, self.unary())
        return e

    def args(self):
        self.expect("OP", "("); args = []; kw = []
        while not self.atop(")"):
            if self.at("ID") and self.atop("=", 1):
                k = self.next().v; self.next(); kw.append((k, self.expr()))
            else:
                a = self.expr()
                if self.atkw("for"):
                    a = ("gen", a, self.comp_clauses())
                args.append(a)
            if not self.atop(")"): self.expect("OP", ",")
        self.next(); return args, kw

    def postfix(self):
        e = self.atom()
        while True:
            if self.atop("("):
                a, kw = self.args(); e = ("call", e, a, kw)
            elif self.atop("["):
                self.next(); e = self.subscript(e); self.expect("OP", "]")
            elif self.atop("."):
                self.next(); name = self.expect("ID").v
                if self.atop("("):
                    a, kw = self.args(); e = ("ufcs", e, name, a, kw, True)
                else: e = ("ufcs", e, name, [], [], False)
            else: return e

    def subscript(self, obj):
        parts = [None]; cur = 0
        if not self.atop(":"): parts[0] = self.expr()
        if not self.atop(":"): return ("index", obj, parts[0])
        while self.atop(":"):
            self.next(); parts.append(None)
            if not self.atop(":") and not self.atop("]"): parts[-1] = self.expr()
        while len(parts) < 3: parts.append(None)
        return ("slice", obj, parts[0], parts[1], parts[2])

    def comp_clauses(self):
        cl = []
        while self.atkw("for") or self.atkw("if"):
            if self.atkw("for"):
                self.next(); tg = self.target_list(); self.expect("KW", "in"); cl.append(("for", tg, self.orx()))
            else:
                self.next(); cl.append(("if", self.orx()))
        return cl

    def atom(self):
        t = self.peek()
        if t.k == "NUM": self.next(); return ("num", t.v)
        if t.k == "STR":
            self.next(); parts = []
            for p in t.v:
                if p[0] == "s": parts.append(p)
                else:
                    src, spec = split_spec(p[1])
                    sub = Parser(lex(src))
                    try:
                        e = sub.expr()
                        while sub.at("NL"): sub.next()
                        if not sub.at("EOF"): sub.err("bad interpolation")
                    except TernSyntaxError as ex:
                        raise TernSyntaxError("in string interpolation: " + ex.msg, t.line)
                    if spec is not None and "{" in spec:   # nested fields: "{x:>{w}}"
                        spec = Parser(lex('"' + spec.replace('"', '\\"') + '"')).atom()
                    parts.append(("e", e, spec))
            return ("str", parts)
        if t.k == "ID": self.next(); return ("name", t.v)
        if t.k == "KW" and t.v in ("true", "false", "nil"):
            self.next(); return ("const", {"true": "True", "false": "False", "nil": "None"}[t.v])
        if self.atop("("):
            self.next()
            if self.atop(")"): self.next(); return ("tuple", [])
            e = self.expr()
            if self.atkw("for"):
                cl = self.comp_clauses(); self.expect("OP", ")"); return ("gen", e, cl)
            if self.atop(","):
                items = [e]
                while self.atop(","):
                    self.next()
                    if self.atop(")"): break
                    items.append(self.expr())
                self.expect("OP", ")"); return ("tuple", items)
            self.expect("OP", ")"); return ("paren", e)
        if self.atop("["):
            self.next(); items = []
            if self.atop("]"): self.next(); return ("list", [])
            e = self.expr()
            if self.atkw("for"):
                cl = self.comp_clauses(); self.expect("OP", "]"); return ("listcomp", e, cl)
            items.append(e)
            while self.atop(","):
                self.next()
                if self.atop("]"): break
                items.append(self.expr())
            self.expect("OP", "]"); return ("list", items)
        if self.atop("{"):
            self.next()
            if self.atop("}"): self.next(); return ("dict", [])
            k = self.expr()
            if self.atop(":"):
                self.next(); v = self.expr()
                if self.atkw("for"):
                    cl = self.comp_clauses(); self.expect("OP", "}"); return ("dictcomp", k, v, cl)
                pairs = [(k, v)]
                while self.atop(","):
                    self.next()
                    if self.atop("}"): break
                    k = self.expr(); self.expect("OP", ":"); pairs.append((k, self.expr()))
                self.expect("OP", "}"); return ("dict", pairs)
            if self.atkw("for"):
                cl = self.comp_clauses(); self.expect("OP", "}"); return ("setcomp", k, cl)
            items = [k]
            while self.atop(","):
                self.next()
                if self.atop("}"): break
                items.append(self.expr())
            self.expect("OP", "}"); return ("set", items)
        self.err("expected an expression")


# ------------------------------------------------------------------ codegen
PYRESERVED = set(keyword.kwlist) | {"True", "False", "None", "_R", "_B", "_memo"}
PYB = {"len", "sum", "max", "min", "abs", "round", "int", "float", "bool", "list", "tuple", "set", "dict",
       "sorted", "reversed", "enumerate", "zip", "range", "ord", "chr", "bin", "hex", "pow", "divmod", "repr", "hash"}

def mangle(n): return n + "_" if n in PYRESERVED else n


class Gen:
    def __init__(self, builtins, userfns):
        self.lines = []; self.lmap = []; self.B = builtins; self.U = userfns

    def emit(self, ind, s, line): self.lines.append("    " * ind + s); self.lmap.append(line)

    def fname(self, n):
        """name used for a UFCS/pipe call target"""
        if n in self.U: return mangle(n)
        if n in self.B: return "_R." + n
        if n in PYB: return "_B." + n
        return None

    def e(self, x):
        k = x[0]
        if k == "num": return repr(x[1])
        if k == "const": return x[1]
        if k == "name": return mangle(x[1])
        if k == "str":
            if all(p[0] == "s" for p in x[1]): return repr("".join(p[1] for p in x[1]))
            return "_R._cat(" + ", ".join(repr(p[1]) if p[0] == "s" else
                (self.e(p[1]) if p[2] is None else
                 f"format({self.e(p[1])}, {repr(p[2]) if isinstance(p[2], str) else self.e(p[2])})") for p in x[1]) + ")"
        if k == "paren": return "(" + self.e(x[1]) + ")"
        if k == "tuple":
            return "(" + "".join(self.e(i) + ", " for i in x[1]) + ")"
        if k == "list": return "[" + ", ".join(self.e(i) for i in x[1]) + "]"
        if k == "set": return "{" + ", ".join(self.e(i) for i in x[1]) + "}"
        if k == "dict": return "{" + ", ".join(self.e(a) + ": " + self.e(b) for a, b in x[1]) + "}"
        if k == "listcomp": return "[" + self.e(x[1]) + self.clauses(x[2]) + "]"
        if k == "gen": return "(" + self.e(x[1]) + self.clauses(x[2]) + ")"
        if k == "setcomp": return "{" + self.e(x[1]) + self.clauses(x[2]) + "}"
        if k == "dictcomp": return "{" + self.e(x[1]) + ": " + self.e(x[2]) + self.clauses(x[3]) + "}"
        if k == "bin": return "(" + self.e(x[2]) + " " + x[1] + " " + self.e(x[3]) + ")"
        if k == "un": return "(" + x[1] + self.e(x[2]) + ")"
        if k == "not": return "(not " + self.e(x[1]) + ")"
        if k == "and": return "(" + self.e(x[1]) + " and " + self.e(x[2]) + ")"
        if k == "or": return "(" + self.e(x[1]) + " or " + self.e(x[2]) + ")"
        if k == "cmp":
            s = self.e(x[2][0])
            for op, v in zip(x[1], x[2][1:]): s += f" {op} " + self.e(v)
            return "(" + s + ")"
        if k == "range":
            b = self.e(x[2]) + (" + 1" if x[3] else "")
            return f"range({self.e(x[1])}, {b})"
        if k == "tern": return f"({self.e(x[2])} if {self.e(x[1])} else {self.e(x[3])})"
        if k == "lambda": return "(lambda " + ", ".join(mangle(p) for p in x[1]) + ": " + self.e(x[2]) + ")"
        if k == "call":
            return self.e(x[1]) + "(" + self.arglist(x[2], x[3]) + ")"
        if k == "pipecall":
            f = self.fname(x[1]) or mangle(x[1]); return f + "(" + self.e(x[2]) + ")"
        if k == "ufcs":
            obj, name, args, kw, called = x[1:]
            f = self.fname(name)
            if f: return f + "(" + self.arglist([obj] + args, kw) + ")"
            if called: return self.e(obj) + "." + name + "(" + self.arglist(args, kw) + ")"
            return f"_R._get({self.e(obj)}, {name!r})"
        if k == "index": return self.e(x[1]) + "[" + self.e(x[2]) + "]"
        if k == "slice":
            f = lambda v: "" if v is None else self.e(v)
            return self.e(x[1]) + "[" + f(x[2]) + ":" + f(x[3]) + (":" + f(x[4]) if x[4] is not None else "") + "]"
        raise Exception("codegen: unknown node " + k)

    def target(self, x):
        if x[0] == "ufcs": return self.e(x[1]) + "." + x[2]
        if x[0] == "tuple": return "(" + "".join(self.target(i) + ", " for i in x[1]) + ")"
        if x[0] == "list": return "[" + ", ".join(self.target(i) for i in x[1]) + "]"
        return self.e(x)

    def arglist(self, args, kw):
        return ", ".join([self.e(a) for a in args] + [mangle(k) + "=" + self.e(v) for k, v in kw])

    def clauses(self, cl):
        s = ""
        for c in cl:
            if c[0] == "for": s += " for " + self.target(c[1]) + " in " + self.e(c[2])
            else: s += " if " + self.e(c[1])
        return s

    def block(self, body, ind, tail=False):
        if not body: self.emit(ind, "pass", 0); return
        defs = [s for s in body if s[0] == "def"]; rest = [s for s in body if s[0] != "def"]
        for s in defs: self.stmt(s, ind, False)
        for i, s in enumerate(rest): self.stmt(s, ind, tail and i == len(rest) - 1)
        if not rest and not defs: self.emit(ind, "pass", 0)

    def stmt(self, s, ind, tail):
        k = s[0]
        if k == "expr":
            e = s[1]
            if tail: self.emit(ind, "return " + self.e(e), s[2]); return
            callee = e[2] if e[0] == "ufcs" else (e[1][1] if e[0] == "call" and e[1][0] == "name" else None)
            if callee in PURE and callee not in self.U:
                raise TernSyntaxError(f"result of `{callee}` is discarded; `{callee}` returns a new value and does not modify its argument (write `x = x.{callee}...`)", s[2])
            self.emit(ind, self.e(e), s[2])
        elif k == "assign":
            self.emit(ind, " = ".join(self.target(t) for t in s[1]) + " = " + self.e(s[2]), s[3])
        elif k == "aug":
            self.emit(ind, self.target(s[1]) + " " + s[2] + " " + self.e(s[3]), s[4])
        elif k == "ret":
            self.emit(ind, "return" + ("" if s[1] is None else " " + self.e(s[1])), s[2])
        elif k == "break": self.emit(ind, "break", s[1])
        elif k == "next": self.emit(ind, "continue", s[1])
        elif k == "if":
            for i, (c, b) in enumerate(s[1]):
                self.emit(ind, ("if " if i == 0 else "elif ") + self.e(c) + ":", s[3])
                self.block(b, ind + 1, tail)
            if s[2] is not None:
                self.emit(ind, "else:", s[3]); self.block(s[2], ind + 1, tail)
        elif k == "for":
            self.emit(ind, "for " + self.target(s[1]) + " in " + self.e(s[2]) + ":", s[4])
            self.block(s[3], ind + 1)
        elif k == "while":
            self.emit(ind, "while " + self.e(s[1]) + ":", s[3]); self.block(s[2], ind + 1)
        elif k == "def":
            _, name, params, body, memo, line = s
            if name in self.B:
                raise TernSyntaxError(f"`{name}` is a builtin; give your function another name", line)
            if memo: self.emit(ind, "@_memo", line)
            ps = ", ".join(mangle(p) + ("" if d is None else "=" + self.e(d)) for p, d in params)
            self.emit(ind, f"def {mangle(name)}({ps}):", line)
            self.block(body, ind + 1, tail=True)
        else:
            raise Exception("codegen: unknown stmt " + k)


def collect_defs(body, out):
    for s in body:
        if s[0] == "def": out.add(s[1]); collect_defs(s[3], out)
        elif s[0] == "if":
            for _, b in s[1]: collect_defs(b, out)
            if s[2]: collect_defs(s[2], out)
        elif s[0] in ("for", "while"): collect_defs(s[-2], out)


PRELUDE = """import functools as _ft
def _memo(f):
    cache = {}
    def _fz(a):
        if isinstance(a, list): return tuple(_fz(x) for x in a)
        if isinstance(a, set): return frozenset(a)
        if isinstance(a, dict): return tuple(sorted(a.items()))
        return a
    @_ft.wraps(f)
    def w(*args):
        k = tuple(_fz(a) for a in args)
        if k in cache: return cache[k]
        r = cache[k] = f(*args); return r
    return w
"""


def compile_tern(src):
    import tern_rt
    builtins = {n for n in dir(tern_rt) if not n.startswith("_")} - {"TernError"}
    ast = Parser(lex(src)).program()
    user = set(); collect_defs(ast, user)
    g = Gen(builtins, user)
    for ln in PRELUDE.rstrip("\n").split("\n"): g.emit(0, ln, 0)
    g.block(ast, 0)
    return "\n".join(g.lines) + "\n", g.lmap


def run(src, path="<prog>", dump=False):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import tern_rt as R
    srclines = src.split("\n")
    def report(kind, line, msg):
        R._flush()
        sys.stderr.write(f"tern: {path}:{line}: {kind}: {msg}\n")
        if 0 < line <= len(srclines): sys.stderr.write("    " + srclines[line - 1].strip() + "\n")
    try:
        py, lmap = compile_tern(src)
    except TernSyntaxError as ex:
        report("syntax error", ex.line, ex.msg); return 2
    if dump: sys.stdout.write(py); return 0
    ns = {n: getattr(R, n) for n in dir(R) if not n.startswith("_")}
    import builtins
    ns["_R"] = R; ns["_B"] = builtins; ns["__name__"] = "__tern__"
    if "IN" in src: ns["IN"] = sys.stdin.read()
    code = compile(py, "<tern>", "exec")
    rc = [0]
    def go():
        try:
            exec(code, ns); R._flush()
        except SystemExit as ex:
            R._flush(); rc[0] = ex.code or 0
        except RecursionError:
            report("runtime error", 0, "recursion too deep"); rc[0] = 1
        except BaseException as ex:
            tl = 0
            for fr in traceback.extract_tb(ex.__traceback__):
                if fr.filename == "<tern>" and fr.lineno and fr.lineno <= len(lmap) and lmap[fr.lineno - 1]:
                    tl = lmap[fr.lineno - 1]
            msg = str(ex)
            if isinstance(ex, NameError) and getattr(ex, "name", None): msg = f"unknown name `{ex.name}`"
            report("runtime error", tl, f"{type(ex).__name__}: {msg}"); rc[0] = 1
    sys.setrecursionlimit(1_000_000); threading.stack_size(512 * 1024 * 1024)
    th = threading.Thread(target=go); th.start(); th.join()
    return rc[0]


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if not a: print(__doc__); sys.exit(2)
    sys.exit(run(open(a[0]).read(), a[0], dump="--py" in sys.argv))
