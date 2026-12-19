import heapq
import sys

data = list(map(int, sys.stdin.read().split()))
n, m, s = data[0], data[1], data[2]
adj = [[] for _ in range(n + 1)]
for k in range(m):
    u, v, w = data[3 + 3 * k], data[4 + 3 * k], data[5 + 3 * k]
    adj[u].append((v, w))
INF = float("inf")
best = [INF] * (n + 1)
best[s] = 0
h = [(0, s)]
while h:
    d, u = heapq.heappop(h)
    if d > best[u]:
        continue
    for v, w in adj[u]:
        nd = d + w
        if nd < best[v]:
            best[v] = nd
            heapq.heappush(h, (nd, v))
print(" ".join(str(-1 if best[i] == INF else best[i]) for i in range(1, n + 1)))
