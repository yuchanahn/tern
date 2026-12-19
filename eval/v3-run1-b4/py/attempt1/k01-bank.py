import sys
import re

AMT = re.compile(r'(\d+)(?:\.(\d{1,2}))?')
ARITY = {"open": 3, "deposit": 3, "withdraw": 3, "transfer": 4, "limit": 3, "close": 2, "month": 1}


def parse_amount(s):
    m = AMT.fullmatch(s)
    if not m:
        return None
    frac = (m.group(2) or "").ljust(2, "0")
    return int(m.group(1)) * 100 + int(frac)


def main():
    balance = {}
    limit = {}
    out = []

    def apply(f):
        cmd = f[0]
        if cmd not in ARITY or len(f) != ARITY[cmd]:
            return "syntax"
        amount = 0
        if cmd not in ("close", "month"):
            amount = parse_amount(f[-1])
            if amount is None:
                return "bad amount"
            if amount == 0 and cmd not in ("open", "limit"):
                return "bad amount"
        if cmd == "open":
            if f[1] in balance:
                return "exists"
            balance[f[1]] = amount
            limit[f[1]] = 0
            return None
        if cmd == "month":
            for k in balance:
                b = balance[k]
                if b < 0:
                    fee = max((-b * 5 + 50) // 100, 100)
                    balance[k] = b - fee
                elif b > 0:
                    balance[k] = b + b // 1000
            return None
        names = f[1:3] if cmd == "transfer" else [f[1]]
        for n in names:
            if n not in balance:
                return "no account"
        x = f[1]
        if cmd == "deposit":
            balance[x] += amount
        elif cmd == "withdraw":
            if balance[x] - amount < -limit[x]:
                return "insufficient"
            balance[x] -= amount
        elif cmd == "transfer":
            y = f[2]
            if x == y:
                return "same account"
            if balance[x] - amount < -limit[x]:
                return "insufficient"
            balance[x] -= amount
            balance[y] += amount
        elif cmd == "limit":
            limit[x] = amount
        elif cmd == "close":
            if balance[x] != 0:
                return "nonzero balance"
            del balance[x]
            del limit[x]
        return None

    lines = sys.stdin.read().split("\n")
    for i, line in enumerate(lines, 1):
        f = line.split()
        if not f:
            continue
        r = apply(f)
        if r is not None:
            out.append("line %d: %s" % (i, r))
    for k in sorted(balance):
        b = balance[k]
        sign = "-" if b < 0 else ""
        m = abs(b)
        out.append("%s %s%d.%02d" % (k, sign, m // 100, m % 100))
    sys.stdout.write("\n".join(out) + ("\n" if out else ""))


main()
