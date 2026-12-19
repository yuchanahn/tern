import heapq
import sys

data = list(map(int, sys.stdin.read().split()))
n, m = data[0], data[1]
adj = [[] for _ in range(n + 1)]
indeg = [0] * (n + 1)
for k in range(m):
    u, v = data[2 + 2 * k], data[3 + 2 * k]
    adj[u].append(v)
    indeg[v] += 1
h = [i for i in range(1, n + 1) if indeg[i] == 0]
heapq.heapify(h)
order = []
while h:
    u = heapq.heappop(h)
    order.append(u)
    for v in adj[u]:
        indeg[v] -= 1
        if indeg[v] == 0:
            heapq.heappush(h, v)
if len(order) < n:
    print("CYCLE")
else:
    print(" ".join(map(str, order)))
