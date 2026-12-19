import sys
import heapq


def main():
    d = sys.stdin.buffer.read().split()
    n, m, s = int(d[0]), int(d[1]), int(d[2])
    adj = [[] for _ in range(n + 1)]
    for i in range(m):
        u = int(d[3 + 3 * i])
        adj[u].append((int(d[4 + 3 * i]), int(d[5 + 3 * i])))
    dist = [-1] * (n + 1)
    h = [(0, s)]
    while h:
        du, u = heapq.heappop(h)
        if dist[u] >= 0:
            continue
        dist[u] = du
        for v, w in adj[u]:
            if dist[v] < 0:
                heapq.heappush(h, (du + w, v))
    print(' '.join(map(str, dist[1:])))


main()
