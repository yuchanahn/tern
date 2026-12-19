import sys
from datetime import date

NAMES = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def parse(s):
    y, m, d = s.split('-')
    return date(int(y), int(m), int(d))


tok = sys.stdin.read().split()
q = int(tok[0])
out = []
for i in range(1, q + 1):
    a = parse(tok[2 * i - 1])
    b = parse(tok[2 * i])
    out.append(f"{(b - a).days} {NAMES[b.weekday()]}")
print('\n'.join(out))
