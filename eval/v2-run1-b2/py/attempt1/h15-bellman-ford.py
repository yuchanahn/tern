import sys

data = sys.stdin.read().split()
n, m, s = int(data[0]), int(data[1]), int(data[2])
edges = []
for i in range(m):
    edges.append((int(data[3 + 3 * i]), int(data[4 + 3 * i]), int(data[5 + 3 * i])))
INF = None
dist = [INF] * (n + 1)
dist[s] = 0
for _ in range(n - 1):
    changed = False
    for u, v, w in edges:
        du = dist[u]
        if du is not None and (dist[v] is None or du + w < dist[v]):
            dist[v] = du + w
            changed = True
    if not changed:
        break
neg = any(dist[u] is not None and (dist[v] is None or dist[u] + w < dist[v]) for u, v, w in edges)
if neg:
    print("NEGATIVE CYCLE")
else:
    print(" ".join("INF" if x is None else str(x) for x in dist[1:]))
