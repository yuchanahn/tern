from fractions import Fraction
import re
x = 7 ** 3000
s = f"{x:,}"
print(len(s), s[:12], s[-8:])
print(f"{1234567:,}", f"{-1234567.891:,.2f}", f"{255:_x}", f"{65535:_b}")
print('%s = %d' % ('a', x)[-20:] if False else len('%s = %d' % ('a', x)))
xs = [3, 8, 11]
print(next((v for v in xs if v > 5), -1), next((v for v in xs if v > 50), -1))
class P:
    def __init__(self, xs):
        self.xs = xs
        self.i = 0
    def take(self):
        self.i += 1
        return self.xs[self.i - 1]
p = P([5, 6, 7])
p.take()
print(p.take())
def gen(n):
    for i in range(n):
        if i == 3:
            return
        yield i * i
print(sum(gen(10)), list(gen(2)))
f = Fraction(3, 4) + Fraction("1/6")
print(f, repr(f), f.numerator, float(f), round(Fraction(7, 2)))
m = 0
for b in [1, 4, 6]:
    m |= 1 << b
m ^= 2
print(m, bin(m))
print([mm.group(1) for mm in re.finditer(r"(\d+)", "a12 b3 c456")])
print(f"{'q'!r} {3.5!s}")
