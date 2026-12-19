import sys
import re

NAME = re.compile(r'[A-Za-z_][A-Za-z0-9_]*')
INT = re.compile(r'-?[0-9]+')
REGS = "abcdefgh"
# operand kinds: R register, X register or int, L label
SHAPES = {
    "mov": "RX", "add": "RX", "sub": "RX", "mul": "RX", "div": "RX", "mod": "RX",
    "jmp": "L", "jz": "XL", "jnz": "XL", "jlt": "XXL", "call": "L", "ret": "",
    "push": "X", "pop": "R", "out": "X", "halt": "",
}
JUMPS = {"jmp", "jz", "jnz", "jlt", "call"}


def wrap(v):
    return (v + 2147483648) % 4294967296 - 2147483648


def parse_operand(tok, kind):
    if kind == "R":
        if len(tok) == 1 and tok in REGS:
            return (True, REGS.index(tok))
        return None
    if kind == "X":
        if len(tok) == 1 and tok in REGS:
            return (True, REGS.index(tok))
        if INT.fullmatch(tok):
            return (False, wrap(int(tok)))
        return None
    if NAME.fullmatch(tok):
        return tok
    return None


def main():
    src = sys.stdin.read().split("\n")
    labels = {}
    prog = []  # (op, operands, line)
    for ln, raw in enumerate(src, 1):
        line = raw.split(";", 1)[0].strip()
        if not line:
            continue
        if ":" in line:
            lab, rest = line.split(":", 1)
            lab = lab.strip()
            if not NAME.fullmatch(lab) or lab in labels:
                print("error: line %d: syntax" % ln)
                return
            labels[lab] = len(prog)
            line = rest.strip()
            if not line:
                continue
        toks = line.split()
        op = toks[0]
        if op not in SHAPES or len(toks) - 1 != len(SHAPES[op]):
            print("error: line %d: syntax" % ln)
            return
        ops = []
        for tok, kind in zip(toks[1:], SHAPES[op]):
            o = parse_operand(tok, kind)
            if o is None:
                print("error: line %d: syntax" % ln)
                return
            ops.append(o)
        prog.append((op, ops, ln))
    for op, ops, ln in prog:
        if op in JUMPS and ops[-1] not in labels:
            print("error: line %d: unknown label" % ln)
            return
    code = []
    for op, ops, ln in prog:
        if op in JUMPS:
            ops = ops[:-1] + [labels[ops[-1]]]
        code.append((op, ops, ln))

    regs = [0] * 8
    stack = []
    out = []
    pc = 0
    steps = 0
    n = len(code)
    err = None

    def val(o):
        return regs[o[1]] if o[0] else o[1]

    while pc < n:
        op, ops, ln = code[pc]
        if steps == 1000000:
            err = (ln, "step limit")
            break
        steps += 1
        pc += 1
        if op == "mov":
            regs[ops[0][1]] = val(ops[1])
        elif op == "add":
            r = ops[0][1]
            regs[r] = wrap(regs[r] + val(ops[1]))
        elif op == "sub":
            r = ops[0][1]
            regs[r] = wrap(regs[r] - val(ops[1]))
        elif op == "mul":
            r = ops[0][1]
            regs[r] = wrap(regs[r] * val(ops[1]))
        elif op == "div" or op == "mod":
            r = ops[0][1]
            x = regs[r]
            y = val(ops[1])
            if y == 0:
                err = (ln, "division by zero")
                break
            q = abs(x) // abs(y)
            if (x < 0) != (y < 0):
                q = -q
            regs[r] = wrap(q) if op == "div" else wrap(x - y * q)
        elif op == "jmp":
            pc = ops[0]
        elif op == "jz":
            if val(ops[0]) == 0:
                pc = ops[1]
        elif op == "jnz":
            if val(ops[0]) != 0:
                pc = ops[1]
        elif op == "jlt":
            if val(ops[0]) < val(ops[1]):
                pc = ops[2]
        elif op == "call":
            if len(stack) >= 10000:
                err = (ln, "stack overflow")
                break
            stack.append(pc)
            pc = ops[0]
        elif op == "ret":
            if not stack:
                err = (ln, "stack empty")
                break
            a = stack.pop()
            if a < 0 or a > n:
                err = (ln, "bad address")
                break
            pc = a
        elif op == "push":
            if len(stack) >= 10000:
                err = (ln, "stack overflow")
                break
            stack.append(val(ops[0]))
        elif op == "pop":
            if not stack:
                err = (ln, "stack empty")
                break
            regs[ops[0][1]] = stack.pop()
        elif op == "out":
            out.append(str(val(ops[0])))
        elif op == "halt":
            break
    if err:
        out.append("error: line %d: %s" % err)
    if out:
        sys.stdout.write("\n".join(out) + "\n")


main()
