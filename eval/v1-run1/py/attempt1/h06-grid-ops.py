import sys


def main():
    d = sys.stdin.read().split()
    R, C, Q = int(d[0]), int(d[1]), int(d[2])
    # lazy row/column offsets; base stores cell value minus offsets at write time
    base = [[0] * C for _ in range(R)]
    ra = [0] * R
    ca = [0] * C
    p = 3
    for _ in range(Q):
        op = d[p]
        if op == 'set':
            r = int(d[p + 1]) - 1
            c = int(d[p + 2]) - 1
            base[r][c] = int(d[p + 3]) - ra[r] - ca[c]
            p += 4
        elif op == 'addrow':
            ra[int(d[p + 1]) - 1] += int(d[p + 2])
            p += 3
        elif op == 'addcol':
            ca[int(d[p + 1]) - 1] += int(d[p + 2])
            p += 3
        else:  # swap
            a = int(d[p + 1]) - 1
            b = int(d[p + 2]) - 1
            base[a], base[b] = base[b], base[a]
            ra[a], ra[b] = ra[b], ra[a]
            p += 3
    out = []
    for r in range(R):
        row = base[r]
        x = ra[r]
        out.append(' '.join(str(row[c] + x + ca[c]) for c in range(C)))
    print('\n'.join(out))


main()
