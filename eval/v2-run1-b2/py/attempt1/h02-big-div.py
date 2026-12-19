import sys

data = sys.stdin.read().split()
q = int(data[0])
out = []
for i in range(q):
    a = int(data[1 + 2 * i])
    b = int(data[2 + 2 * i])
    out.append(f"{a // b} {-((-a) // b)}")
print("\n".join(out))
