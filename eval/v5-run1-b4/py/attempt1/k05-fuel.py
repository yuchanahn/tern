import sys
import heapq


def main():
    data = list(map(int, sys.stdin.read().split()))
    pos = 0
    n, m = data[0], data[1]
    pos = 2
    price = data[pos:pos + n]
    pos += n
    graph = [[] for _ in range(n)]
    for _ in range(m):
        u, v, d = data[pos], data[pos + 1], data[pos + 2]
        pos += 3
        graph[u].append((d, v))
        graph[v].append((d, u))
    for g in graph:
        g.sort()
    q = data[pos]
    pos += 1
    out = []
    for _ in range(q):
        cap, s, t = data[pos], data[pos + 1], data[pos + 2]
        pos += 3
        width = cap + 1
        INF = float('inf')
        best = [INF] * (n * width)
        best[s * width] = 0
        pq = [(0, s, 0)]
        answer = None
        while pq:
            cost, u, fuel = heapq.heappop(pq)
            if cost > best[u * width + fuel]:
                continue
            if u == t:
                answer = cost
                break
            if fuel < cap:
                nc = cost + price[u]
                idx = u * width + fuel + 1
                if nc < best[idx]:
                    best[idx] = nc
                    heapq.heappush(pq, (nc, u, fuel + 1))
            for d, v in graph[u]:
                if d > fuel:
                    break
                idx = v * width + fuel - d
                if cost < best[idx]:
                    best[idx] = cost
                    heapq.heappush(pq, (cost, v, fuel - d))
        out.append('impossible' if answer is None else str(answer))
    sys.stdout.write('\n'.join(out) + '\n')


main()
