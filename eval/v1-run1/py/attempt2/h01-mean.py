import sys

d = sys.stdin.read().split()
n = int(d[0])
s = sum(int(x) for x in d[1:n + 1])
# exact rounding with integers: half away from zero
a = abs(s) * 100
r = (2 * a + n) // (2 * n)
sg = '-' if s < 0 and r > 0 else ''
print(f"{sg}{r // 100}.{r % 100:02d}")
