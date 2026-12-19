import sys

data = list(map(int, sys.stdin.read().split()))
q = data[0]
ns = data[1:q + 1]
lim = max(ns + [1])
is_p = bytearray([1]) * (lim + 1)
is_p[0] = 0
is_p[1] = 0
i = 2
while i * i <= lim:
    if is_p[i]:
        is_p[i * i::i] = bytearray(len(range(i * i, lim + 1, i)))
    i += 1
cnt = [0] * (lim + 1)
c = 0
for x in range(lim + 1):
    c += is_p[x]
    cnt[x] = c
if ns:
    sys.stdout.write("\n".join(str(cnt[x]) for x in ns) + "\n")
