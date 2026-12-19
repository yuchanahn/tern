import sys

M = 1000000007


def fib(n):
    # fast doubling: returns (F(n), F(n+1))
    if n == 0:
        return (0, 1)
    a, b = fib(n >> 1)
    c = a * ((2 * b - a) % M) % M
    d = (a * a + b * b) % M
    return (d, (c + d) % M) if n & 1 else (c, d)


tok = sys.stdin.read().split()
q = int(tok[0])
print('\n'.join(str(fib(int(t))[0]) for t in tok[1:q + 1]))
