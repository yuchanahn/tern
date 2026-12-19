import sys
from collections import deque

P = 1000000007
data = sys.stdin.buffer.read().split()
n, m = int(data[0]), int(data[1])
adj = [[] for _ in range(n + 1)]
for i in range(m):
    u = int(data[2 + 2 * i])
    v = int(data[3 + 2 * i])
    adj[u].append(v)
    adj[v].append(u)
dist = [-1] * (n + 1)
ways = [0] * (n + 1)
dist[1] = 0
ways[1] = 1
dq = deque([1])
while dq:
    u = dq.popleft()
    for v in adj[u]:
        if dist[v] < 0:
            dist[v] = dist[u] + 1
            ways[v] = ways[u]
            dq.append(v)
        elif dist[v] == dist[u] + 1:
            ways[v] = (ways[v] + ways[u]) % P
print(ways[n])
