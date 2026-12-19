import sys


def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    lines = [l.rstrip('\r') for l in lines]
    sep = lines.index('---')
    a = lines[:sep]
    b = lines[sep + 1:]
    ids = {}
    ai = [ids.setdefault(x, len(ids)) for x in a]
    bi = [ids.setdefault(x, len(ids)) for x in b]
    n, m = len(a), len(b)
    # suffix LCS table
    lcs = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        row = lcs[i]
        below = lcs[i + 1]
        x = ai[i]
        for j in range(m - 1, -1, -1):
            if x == bi[j]:
                row[j] = below[j + 1] + 1
            else:
                r = row[j + 1]
                d = below[j]
                row[j] = r if r > d else d
    out = []
    i = j = 0
    while i < n or j < m:
        if i < n and lcs[i + 1][j] == lcs[i][j]:
            out.append('- ' + a[i])
            i += 1
        elif i < n and j < m and ai[i] == bi[j] and lcs[i + 1][j + 1] + 1 == lcs[i][j]:
            out.append('  ' + a[i])
            i += 1
            j += 1
        else:
            out.append('+ ' + b[j])
            j += 1
    if out:
        sys.stdout.write('\n'.join(out) + '\n')


main()
