import sys
from fractions import Fraction


def main():
    data = sys.stdin.read().split()
    n = int(data[0])
    vals = list(map(int, data[1:]))
    rows = [[Fraction(v) for v in vals[r * (n + 1):(r + 1) * (n + 1)]] for r in range(n)]

    rank = 0
    for col in range(n):
        pivot = None
        for r in range(rank, n):
            if rows[r][col] != 0:
                pivot = r
                break
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        pr = rows[rank]
        inv = pr[col]
        pr[:] = [x / inv for x in pr]
        for r in range(n):
            if r != rank and rows[r][col] != 0:
                f = rows[r][col]
                rows[r] = [a - f * b for a, b in zip(rows[r], pr)]
        rank += 1

    for r in range(rank, n):
        if rows[r][n] != 0:
            print('no solution')
            return
    if rank < n:
        print('infinitely many')
        return
    out = []
    for i in range(n):
        v = rows[i][n]
        if v.denominator == 1:
            out.append('x%d = %d' % (i + 1, v.numerator))
        else:
            out.append('x%d = %d/%d' % (i + 1, v.numerator, v.denominator))
    sys.stdout.write('\n'.join(out) + '\n')


main()
