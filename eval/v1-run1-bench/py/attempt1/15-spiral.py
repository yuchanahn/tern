import sys

d = sys.stdin.read().split()
R, C = int(d[0]), int(d[1])
a = d[2:]
res = []
top, bot, lo, hi = 0, R - 1, 0, C - 1
while top <= bot and lo <= hi:
    for j in range(lo, hi + 1):
        res.append(a[top * C + j])
    top += 1
    for i in range(top, bot + 1):
        res.append(a[i * C + hi])
    hi -= 1
    if top <= bot:
        for j in range(hi, lo - 1, -1):
            res.append(a[bot * C + j])
        bot -= 1
    if lo <= hi:
        for i in range(bot, top - 1, -1):
            res.append(a[i * C + lo])
        lo += 1
print(' '.join(res))
