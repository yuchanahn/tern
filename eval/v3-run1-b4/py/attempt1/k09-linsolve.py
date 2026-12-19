import sys
from fractions import Fraction


def main():
    data = list(map(int, sys.stdin.read().split()))
    n = data[0]
    m = [[Fraction(x) for x in data[1 + i * (n + 1):1 + (i + 1) * (n + 1)]] for i in range(n)]
    pivots = []
    r = 0
    for c in range(n):
        k = r
        while k < n and m[k][c] == 0:
            k += 1
        if k == n:
            continue
        m[r], m[k] = m[k], m[r]
        p = m[r][c]
        m[r] = [x / p for x in m[r]]
        for i in range(n):
            if i != r and m[i][c] != 0:
                f = m[i][c]
                m[i] = [a - f * b for a, b in zip(m[i], m[r])]
        pivots.append(c)
        r += 1
    if any(m[i][n] != 0 for i in range(r, n)):
        print("no solution")
        return
    if r < n:
        print("infinitely many")
        return
    out = []
    for i, c in enumerate(pivots):
        x = m[i][n]
        if x.denominator == 1:
            out.append("x%d = %d" % (c + 1, x.numerator))
        else:
            out.append("x%d = %d/%d" % (c + 1, x.numerator, x.denominator))
    print("\n".join(out))


main()
