import sys, re

FIELDS = {'open': 3, 'deposit': 3, 'withdraw': 3, 'transfer': 4, 'limit': 3, 'close': 2, 'month': 1}
AMOUNT = re.compile(r'(\d+)(?:\.(\d{1,2}))?')


def parse_amount(s):
    m = AMOUNT.fullmatch(s)
    if not m or not s.isascii():
        return None
    whole, frac = m.group(1), m.group(2)
    value = int(whole) * 100
    if frac:
        value += int(frac.ljust(2, '0'))
    return value


def main():
    balance = {}
    limit = {}
    out = []

    def execute(parts):
        cmd = parts[0]
        if cmd not in FIELDS or len(parts) != FIELDS[cmd]:
            return 'syntax'
        amount = 0
        if cmd not in ('close', 'month'):
            amount = parse_amount(parts[-1])
            if amount is None:
                return 'bad amount'
            if amount == 0 and cmd not in ('open', 'limit'):
                return 'bad amount'
        if cmd == 'open':
            if parts[1] in balance:
                return 'exists'
            balance[parts[1]] = amount
            limit[parts[1]] = 0
            return None
        if cmd == 'month':
            for name, b in balance.items():
                if b < 0:
                    fee = max(100, (-b * 5 + 50) // 100)
                    balance[name] = b - fee
                elif b > 0:
                    balance[name] = b + b // 1000
            return None
        name = parts[1]
        if name not in balance:
            return 'no account'
        if cmd == 'transfer' and parts[2] not in balance:
            return 'no account'
        if cmd == 'deposit':
            balance[name] += amount
        elif cmd == 'withdraw':
            if balance[name] - amount < -limit[name]:
                return 'insufficient'
            balance[name] -= amount
        elif cmd == 'transfer':
            to = parts[2]
            if name == to:
                return 'same account'
            if balance[name] - amount < -limit[name]:
                return 'insufficient'
            balance[name] -= amount
            balance[to] += amount
        elif cmd == 'limit':
            limit[name] = amount
        elif cmd == 'close':
            if balance[name] != 0:
                return 'nonzero balance'
            del balance[name]
            del limit[name]
        return None

    for lineno, line in enumerate(sys.stdin.read().split('\n'), 1):
        parts = line.split()
        if not parts:
            continue
        reason = execute(parts)
        if reason:
            out.append('line %d: %s' % (lineno, reason))

    for name in sorted(balance):
        b = balance[name]
        sign = '-' if b < 0 else ''
        out.append('%s %s%d.%02d' % (name, sign, abs(b) // 100, abs(b) % 100))
    sys.stdout.write(''.join(s + '\n' for s in out))


main()
