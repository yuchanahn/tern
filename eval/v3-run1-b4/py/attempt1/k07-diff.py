import sys


def main():
    text = sys.stdin.read()
    lines = text.split("\n")
    if text.endswith("\n"):
        lines.pop()
    sep = lines.index("---")
    a = lines[:sep]
    b = lines[sep + 1:]
    n, m = len(a), len(b)
    # cost[i][j]: minimal edits from a[i:] to b[j:]
    cost = [[0] * (m + 1) for _ in range(n + 1)]
    for j in range(m + 1):
        cost[n][j] = m - j
    for i in range(n - 1, -1, -1):
        row = cost[i]
        below = cost[i + 1]
        row[m] = n - i
        ai = a[i]
        for j in range(m - 1, -1, -1):
            v = below[j] + 1
            w = row[j + 1] + 1
            if w < v:
                v = w
            if ai == b[j] and below[j + 1] < v:
                v = below[j + 1]
            row[j] = v
    out = []
    i = j = 0
    while i < n or j < m:
        if i < n and cost[i + 1][j] + 1 == cost[i][j]:
            out.append("- " + a[i])
            i += 1
        elif i < n and j < m and a[i] == b[j] and cost[i + 1][j + 1] == cost[i][j]:
            out.append("  " + a[i])
            i += 1
            j += 1
        else:
            out.append("+ " + b[j])
            j += 1
    if out:
        sys.stdout.write("\n".join(out) + "\n")


main()
