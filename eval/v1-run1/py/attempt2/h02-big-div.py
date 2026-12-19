import sys

d = sys.stdin.read().split()
q = int(d[0])
out = []
for i in range(q):
    a = int(d[1 + 2 * i])
    b = int(d[2 + 2 * i])
    out.append(f"{a // b} {-((-a) // b)}")
print('\n'.join(out))
