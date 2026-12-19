import sys

data = sys.stdin.read().split()
n = int(data[0])
s = sum(int(x) for x in data[1 : n + 1])
a = abs(s) * 100
q = (2 * a + n) // (2 * n)
sign = "-" if s < 0 and q > 0 else ""
print(f"{sign}{q // 100}.{q % 100:02d}")
