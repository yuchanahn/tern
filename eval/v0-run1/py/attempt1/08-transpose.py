import sys

data = list(map(int, sys.stdin.read().split()))
r, c = data[0], data[1]
vals = data[2:2 + r * c]
out = []
for j in range(c):
    out.append(" ".join(str(vals[i * c + j]) for i in range(r)))
if out:
    sys.stdout.write("\n".join(out) + "\n")
