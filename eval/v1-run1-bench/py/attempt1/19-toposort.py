import sys
import heapq


def main():
    d = sys.stdin.buffer.read().split()
    n, m = int(d[0]), int(d[1])
    adj = [[] for _ in range(n + 1)]
    indeg = [0] * (n + 1)
    for i in range(m):
        u = int(d[2 + 2 * i])
        v = int(d[3 + 2 * i])
        adj[u].append(v)
        indeg[v] += 1
    h = [v for v in range(1, n + 1) if indeg[v] == 0]
    heapq.heapify(h)
    order = []
    while h:
        u = heapq.heappop(h)
        order.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                heapq.heappush(h, v)
    print(' '.join(map(str, order)) if len(order) == n else "CYCLE")


main()
