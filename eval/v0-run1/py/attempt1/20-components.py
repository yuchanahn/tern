import sys

data = list(map(int, sys.stdin.read().split()))
n, m = data[0], data[1]
parent = list(range(n + 1))
size = [1] * (n + 1)


def find(x):
    root = x
    while parent[root] != root:
        root = parent[root]
    while parent[x] != root:
        parent[x], x = root, parent[x]
    return root


for k in range(m):
    a, b = find(data[2 + 2 * k]), find(data[3 + 2 * k])
    if a != b:
        if size[a] < size[b]:
            a, b = b, a
        parent[b] = a
        size[a] += size[b]
sizes = sorted((size[i] for i in range(1, n + 1) if find(i) == i), reverse=True)
print(len(sizes))
print(" ".join(map(str, sizes)))
