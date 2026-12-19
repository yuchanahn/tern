import sys

VALS = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
        (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]


def rom(n):
    r = []
    for v, s in VALS:
        while n >= v:
            r.append(s)
            n -= v
    return "".join(r)


TO_NUM = {rom(i): i for i in range(1, 4000)}
data = sys.stdin.read().split()
q = int(data[0])
out = []
for t in data[1 : q + 1]:
    if t.isdigit() and t.isascii():
        v = int(t)
        out.append(rom(v) if 1 <= v <= 3999 else "INVALID")
    else:
        out.append(str(TO_NUM[t]) if t in TO_NUM else "INVALID")
if out:
    print("\n".join(out))
