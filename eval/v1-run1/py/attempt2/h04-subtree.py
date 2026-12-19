import sys


def main():
    d = sys.stdin.buffer.read().split()
    n = int(d[0])
    adj = [[] for _ in range(n + 1)]
    for i in range(n - 1):
        u = int(d[1 + 2 * i])
        v = int(d[2 + 2 * i])
        adj[u].append(v)
        adj[v].append(u)
    parent = [0] * (n + 1)
    parent[1] = -1
    order = [1]
    for u in order:  # BFS; list grows while iterating
        pu = parent[u]
        for v in adj[u]:
            if v != pu:
                parent[v] = u
                order.append(v)
    size = [1] * (n + 1)
    for u in reversed(order):
        p = parent[u]
        if p > 0:
            size[p] += size[u]
    print(' '.join(map(str, size[1:])))


main()
