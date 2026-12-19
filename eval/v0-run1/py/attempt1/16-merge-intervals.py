import sys

data = list(map(int, sys.stdin.read().split()))
n = data[0]
iv = sorted((data[1 + 2 * i], data[2 + 2 * i]) for i in range(n))
res = []
for l, r in iv:
    if res and l <= res[-1][1]:
        res[-1][1] = max(res[-1][1], r)
    else:
        res.append([l, r])
if res:
    sys.stdout.write("\n".join(f"{l} {r}" for l, r in res) + "\n")
