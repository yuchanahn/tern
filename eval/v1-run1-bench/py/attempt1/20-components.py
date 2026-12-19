import sys


def main():
    d = sys.stdin.buffer.read().split()
    n, m = int(d[0]), int(d[1])
    parent = list(range(n + 1))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i in range(m):
        a = find(int(d[2 + 2 * i]))
        b = find(int(d[3 + 2 * i]))
        if a != b:
            parent[a] = b
    size = {}
    for v in range(1, n + 1):
        r = find(v)
        size[r] = size.get(r, 0) + 1
    sizes = sorted(size.values(), reverse=True)
    print(len(sizes))
    print(' '.join(map(str, sizes)))


main()
