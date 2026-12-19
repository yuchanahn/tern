import sys
from datetime import date

W = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
data = sys.stdin.read().split()
q = int(data[0])
out = []
for i in range(q):
    a = date(*map(int, data[1 + 2 * i].split("-")))
    b = date(*map(int, data[2 + 2 * i].split("-")))
    out.append(f"{(b - a).days} {W[b.weekday()]}")
if out:
    print("\n".join(out))
