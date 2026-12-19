import sys

lines = sys.stdin.read().split("\n")
n = int(lines[0])
bal = {}
frozen = set()


def amount(s):
    try:
        return int(s)
    except ValueError:
        return 0  # non-number amount is rejected like 0


def apply(p):
    if not p:
        return False
    cmd = p[0]
    if cmd == "open" and len(p) == 2:
        if p[1] in bal:
            return False
        bal[p[1]] = 0
    elif cmd == "deposit" and len(p) == 3:
        a, x = p[1], amount(p[2])
        if a not in bal or a in frozen or x <= 0:
            return False
        bal[a] += x
    elif cmd == "withdraw" and len(p) == 3:
        a, x = p[1], amount(p[2])
        if a not in bal or a in frozen or x <= 0 or bal[a] < x:
            return False
        bal[a] -= x
    elif cmd == "transfer" and len(p) == 4:
        a, b, x = p[1], p[2], amount(p[3])
        if a not in bal or b not in bal or a == b:
            return False
        if a in frozen or b in frozen or x <= 0 or bal[a] < x:
            return False
        bal[a] -= x
        bal[b] += x
    elif cmd == "freeze" and len(p) == 2:
        if p[1] not in bal or p[1] in frozen:
            return False
        frozen.add(p[1])
    elif cmd == "unfreeze" and len(p) == 2:
        if p[1] not in frozen:
            return False
        frozen.remove(p[1])
    else:
        return False
    return True


rej = 0
for i in range(1, n + 1):
    p = (lines[i] if i < len(lines) else "").split()
    if not apply(p):
        rej += 1
for a in sorted(bal):
    print(f"{a} {bal[a]} frozen" if a in frozen else f"{a} {bal[a]}")
print(f"rejected {rej}")
