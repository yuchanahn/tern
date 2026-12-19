import sys

d = sys.stdin.read().split()
r, c = int(d[0]), int(d[1])
a = d[2:2 + r * c]
out = []
for j in range(c):
    out.append(' '.join(a[i * c + j] for i in range(r)))
print('\n'.join(out))
