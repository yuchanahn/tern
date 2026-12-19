import sys

data = list(map(int, sys.stdin.read().split()))
n, cap = data[0], data[1]
dp = [0] * (cap + 1)
for k in range(n):
    w, v = data[2 + 2 * k], data[3 + 2 * k]
    for c in range(cap, w - 1, -1):
        dp[c] = max(dp[c], dp[c - w] + v)
print(dp[cap])
