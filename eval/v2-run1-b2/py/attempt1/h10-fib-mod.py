import sys

P = 1000000007


def fib(n):
    # returns (F(n), F(n+1))
    if n == 0:
        return 0, 1
    a, b = fib(n >> 1)
    c = a * ((2 * b - a) % P) % P
    d = (a * a + b * b) % P
    if n & 1:
        return d, (c + d) % P
    return c, d


data = sys.stdin.read().split()
q = int(data[0])
print("\n".join(str(fib(int(x))[0]) for x in data[1 : q + 1]))
