import sys

rev = {}
for ln in sys.stdin.read().split("\n"):
    if ln.strip() == "":
        continue
    r, p, q, pr = ln.split(",")
    key = (r, p)
    rev[key] = rev.get(key, 0) + int(q) * int(pr)


def money(c):
    return f"{c // 100:,}.{c % 100:02d}"


items = sorted(rev.items(), key=lambda kv: (-kv[1], kv[0][0], kv[0][1]))
rows = [[r, p, money(v)] for (r, p), v in items]
total = sum(rev.values())
head = ["Region", "Product", "Revenue"]
foot = ["TOTAL", "", money(total)]
tab = [head] + rows + [foot]
w = [max(len(r[i]) for r in tab) for i in range(3)]


def fmt(r):
    return r[0].ljust(w[0]) + " | " + r[1].ljust(w[1]) + " | " + r[2].rjust(w[2])


sep = "-+-".join("-" * x for x in w)
out = [fmt(head), sep] + [fmt(r) for r in rows] + [sep, fmt(foot)]
print("\n".join(out))
