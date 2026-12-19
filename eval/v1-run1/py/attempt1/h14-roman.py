import sys

VALS = [(1000, 'M'), (900, 'CM'), (500, 'D'), (400, 'CD'), (100, 'C'), (90, 'XC'),
        (50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')]


def to_roman(n):
    s = []
    for v, r in VALS:
        while n >= v:
            s.append(r)
            n -= v
    return ''.join(s)


canon = {to_roman(i): i for i in range(1, 4000)}

tok = sys.stdin.read().split()
q = int(tok[0])
out = []
for t in tok[1:q + 1]:
    if t.isascii() and t.isdigit():
        n = int(t)
        out.append(to_roman(n) if 1 <= n <= 3999 else 'INVALID')
    else:
        out.append(str(canon.get(t, 'INVALID')))
print('\n'.join(out))
