import sys

d = sys.stdin.buffer.read().split()
q = int(d[0])
ns = list(map(int, d[1:q + 1]))
top = max(ns + [1])
sieve = bytearray([1]) * (top + 1)
sieve[0] = 0
sieve[1] = 0
for p in range(2, int(top ** 0.5) + 1):
    if sieve[p]:
        sieve[p * p::p] = bytearray(len(range(p * p, top + 1, p)))
pref = [0] * (top + 1)
c = 0
for i in range(top + 1):
    c += sieve[i]
    pref[i] = c
print('\n'.join(str(pref[n]) for n in ns))
