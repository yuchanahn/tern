import sys

d = sys.stdin.read().split()
n, W = int(d[0]), int(d[1])
dp = [0] * (W + 1)
for i in range(n):
    w = int(d[2 + 2 * i])
    v = int(d[3 + 2 * i])
    for c in range(W, w - 1, -1):
        if dp[c - w] + v > dp[c]:
            dp[c] = dp[c - w] + v
print(dp[W])
