import sys, re

LABEL = re.compile(r'[A-Za-z_][A-Za-z0-9_]*\Z')
LITERAL = re.compile(r'-?[0-9]+\Z')
REGS = 'abcdefgh'

# operand kinds: R register, X register or literal, L label
SIGS = {
    'mov': 'RX', 'add': 'RX', 'sub': 'RX', 'mul': 'RX', 'div': 'RX', 'mod': 'RX',
    'jmp': 'L', 'jz': 'XL', 'jnz': 'XL', 'jlt': 'XXL', 'call': 'L', 'ret': '',
    'push': 'X', 'pop': 'R', 'out': 'X', 'halt': '',
}


def wrap(v):
    return ((v + 2147483648) & 0xFFFFFFFF) - 2147483648


def tdiv(x, y):
    q = abs(x) // abs(y)
    return q if (x < 0) == (y < 0) else -q


class Fail(Exception):
    def __init__(self, line, msg):
        self.line = line
        self.msg = msg


def main():
    lines = sys.stdin.read().split('\n')
    instrs = []   # (line, op, operands)
    labels = {}
    for lineno, raw in enumerate(lines, 1):
        text = raw.split(';', 1)[0].strip()
        if not text:
            continue
        if ':' in text:
            name, _, rest = text.partition(':')
            name = name.strip()
            if not LABEL.match(name) or name in labels:
                print('error: line %d: syntax' % lineno)
                return
            labels[name] = len(instrs)
            text = rest.strip()
            if not text:
                continue
        parts = text.split()
        op = parts[0]
        args = parts[1:]
        sig = SIGS.get(op)
        if sig is None or len(args) != len(sig):
            print('error: line %d: syntax' % lineno)
            return
        operands = []
        for kind, a in zip(sig, args):
            if kind == 'L':
                if not LABEL.match(a):
                    print('error: line %d: syntax' % lineno)
                    return
                operands.append(a)
            elif a in REGS and len(a) == 1:
                operands.append(('r', REGS.index(a)))
            elif kind == 'X' and LITERAL.match(a):
                operands.append(('i', wrap(int(a))))
            else:
                print('error: line %d: syntax' % lineno)
                return
        instrs.append((lineno, op, operands))

    for lineno, op, operands in instrs:
        if op in ('jmp', 'jz', 'jnz', 'jlt', 'call') and operands[-1] not in labels:
            print('error: line %d: unknown label' % lineno)
            return

    n = len(instrs)
    regs = [0] * 8
    stack = []
    out = []

    def val(o):
        return regs[o[1]] if o[0] == 'r' else o[1]

    pc = 0
    steps = 0
    err = None
    try:
        while 0 <= pc < n:
            lineno, op, ops = instrs[pc]
            if steps == 1000000:
                raise Fail(lineno, 'step limit')
            steps += 1
            pc += 1
            if op == 'mov':
                regs[ops[0][1]] = val(ops[1])
            elif op == 'add':
                regs[ops[0][1]] = wrap(regs[ops[0][1]] + val(ops[1]))
            elif op == 'sub':
                regs[ops[0][1]] = wrap(regs[ops[0][1]] - val(ops[1]))
            elif op == 'mul':
                regs[ops[0][1]] = wrap(regs[ops[0][1]] * val(ops[1]))
            elif op == 'div' or op == 'mod':
                y = val(ops[1])
                if y == 0:
                    raise Fail(lineno, 'division by zero')
                x = regs[ops[0][1]]
                q = tdiv(x, y)
                regs[ops[0][1]] = wrap(q) if op == 'div' else wrap(x - y * q)
            elif op == 'jmp':
                pc = labels[ops[0]]
            elif op == 'jz':
                if val(ops[0]) == 0:
                    pc = labels[ops[1]]
            elif op == 'jnz':
                if val(ops[0]) != 0:
                    pc = labels[ops[1]]
            elif op == 'jlt':
                if val(ops[0]) < val(ops[1]):
                    pc = labels[ops[2]]
            elif op == 'call':
                if len(stack) >= 10000:
                    raise Fail(lineno, 'stack overflow')
                stack.append(pc)
                pc = labels[ops[0]]
            elif op == 'ret':
                if not stack:
                    raise Fail(lineno, 'stack empty')
                addr = stack.pop()
                if addr < 0 or addr > n:
                    raise Fail(lineno, 'bad address')
                pc = addr
            elif op == 'push':
                if len(stack) >= 10000:
                    raise Fail(lineno, 'stack overflow')
                stack.append(val(ops[0]))
            elif op == 'pop':
                if not stack:
                    raise Fail(lineno, 'stack empty')
                regs[ops[0][1]] = stack.pop()
            elif op == 'out':
                out.append(str(val(ops[0])))
            elif op == 'halt':
                break
    except Fail as f:
        err = 'error: line %d: %s' % (f.line, f.msg)
    if err:
        out.append(err)
    sys.stdout.write(''.join(s + '\n' for s in out))


main()
