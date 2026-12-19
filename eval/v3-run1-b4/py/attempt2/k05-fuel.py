import sys
import heapq


def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    n, m = data[0], data[1]
    price = data[2:2 + n]
    adj = [[] for _ in range(n)]
    p = 2 + n
    for _ in range(m):
        u, v, d = data[p], data[p + 1], data[p + 2]
        p += 3
        adj[u].append((v, d))
        adj[v].append((u, d))
    q = data[p]
    p += 1
    out = []
    for _ in range(q):
        cap, s, t = data[p], data[p + 1], data[p + 2]
        p += 3
        out.append(solve(n, price, adj, cap, s, t))
    sys.stdout.write("\n".join(out) + "\n")


def solve(n, price, adj, cap, s, t):
    width = cap + 1
    total = n * width
    INF = float("inf")
    dist = [INF] * total
    start = s * width
    dist[start] = 0
    heap = [start]  # encoded as cost * total + state
    while heap:
        key = heapq.heappop(heap)
        cost, state = divmod(key, total)
        if cost > dist[state]:
            continue
        city, fuel = divmod(state, width)
        if city == t:
            return str(cost)
        if fuel < cap:
            nc = cost + price[city]
            if nc < dist[state + 1]:
                dist[state + 1] = nc
                heapq.heappush(heap, nc * total + state + 1)
        for nb, d in adj[city]:
            if d <= fuel:
                ns = nb * width + fuel - d
                if cost < dist[ns]:
                    dist[ns] = cost
                    heapq.heappush(heap, cost * total + ns)
    return "impossible"


main()
