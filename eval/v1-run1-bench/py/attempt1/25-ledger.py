import sys


def amount(x):
    try:
        return int(x)
    except ValueError:
        return None


def main():
    lines = sys.stdin.read().split('\n')
    n = int(lines[0])
    bal = {}
    frozen = set()

    def live(a):
        return a in bal and a not in frozen

    def run(p):
        if not p:
            return False
        c = p[0]
        if c == 'open' and len(p) == 2:
            if p[1] in bal:
                return False
            bal[p[1]] = 0
            return True
        if c == 'deposit' and len(p) == 3:
            a, x = p[1], amount(p[2])
            if x is None or not live(a) or x <= 0:
                return False
            bal[a] += x
            return True
        if c == 'withdraw' and len(p) == 3:
            a, x = p[1], amount(p[2])
            if x is None or not live(a) or x <= 0 or bal[a] < x:
                return False
            bal[a] -= x
            return True
        if c == 'transfer' and len(p) == 4:
            a, b, x = p[1], p[2], amount(p[3])
            if x is None or not live(a) or not live(b) or a == b or x <= 0 or bal[a] < x:
                return False
            bal[a] -= x
            bal[b] += x
            return True
        if c == 'freeze' and len(p) == 2:
            if p[1] not in bal or p[1] in frozen:
                return False
            frozen.add(p[1])
            return True
        if c == 'unfreeze' and len(p) == 2:
            if p[1] not in frozen:
                return False
            frozen.remove(p[1])
            return True
        return False

    rejected = 0
    for i in range(1, n + 1):
        ln = lines[i] if i < len(lines) else ''
        if not run(ln.split()):
            rejected += 1
    out = []
    for a in sorted(bal):
        out.append(f"{a} {bal[a]}" + (" frozen" if a in frozen else ""))
    out.append(f"rejected {rejected}")
    print('\n'.join(out))


main()
