import sys


def main():
    d = sys.stdin.read().split()
    n, m, s = int(d[0]), int(d[1]), int(d[2])
    es = [(int(d[3 + 3 * i]), int(d[4 + 3 * i]), int(d[5 + 3 * i])) for i in range(m)]
    INF = None
    dist = [INF] * (n + 1)
    dist[s] = 0
    neg = False
    for it in range(n):
        changed = False
        for u, v, w in es:
            du = dist[u]
            if du is not None:
                nd = du + w
                if dist[v] is None or nd < dist[v]:
                    dist[v] = nd
                    changed = True
        if not changed:
            break
        if it == n - 1:
            neg = True  # still relaxing after n-1 rounds
    if neg:
        print("NEGATIVE CYCLE")
    else:
        print(' '.join('INF' if x is None else str(x) for x in dist[1:]))


main()
