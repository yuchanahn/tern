import sys

d = sys.stdin.read().split()
n = int(d[0])
iv = sorted((int(d[1 + 2 * i]), int(d[2 + 2 * i])) for i in range(n))
merged = []
for l, r in iv:
    if merged and l <= merged[-1][1]:
        merged[-1][1] = max(merged[-1][1], r)
    else:
        merged.append([l, r])
if merged:
    print('\n'.join(f"{l} {r}" for l, r in merged))
