import sys

d = sys.stdin.read().split()
n = int(d[0])
cs = [(d[1 + 3 * i], int(d[2 + 3 * i]), int(d[3 + 3 * i])) for i in range(n)]
cs.sort(key=lambda c: (-c[1], c[2]))  # stable: ties keep input order
out = []
rank = 0
for i, c in enumerate(cs):
    if i == 0 or (c[1], c[2]) != (cs[i - 1][1], cs[i - 1][2]):
        rank = i + 1
    out.append(f"{rank} {c[0]}")
print('\n'.join(out))
