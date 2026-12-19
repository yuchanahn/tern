import sys

data = sys.stdin.read().split()
n = int(data[0])
people = []
for i in range(n):
    people.append((data[1 + 3 * i], int(data[2 + 3 * i]), int(data[3 + 3 * i])))
people.sort(key=lambda p: (-p[1], p[2]))
out = []
rank = 0
for i, (name, sc, tm) in enumerate(people):
    if i == 0 or (sc, tm) != people[i - 1][1:]:
        rank = i + 1
    out.append(f"{rank} {name}")
if out:
    print("\n".join(out))
