import sys


def money(c):
    return "{:,}.{:02d}".format(c // 100, c % 100)


def main():
    rev = {}
    for line in sys.stdin.read().split("\n"):
        if not line.strip():
            continue
        region, product, qty, price = line.split(",")
        key = (region, product)
        rev[key] = rev.get(key, 0) + int(qty) * int(price)
    rows = sorted(rev.items(), key=lambda kv: (-kv[1], kv[0][0], kv[0][1]))
    total = sum(rev.values())
    table = [(r, p, money(v)) for (r, p), v in rows]
    head = ("Region", "Product", "Revenue")
    foot = ("TOTAL", "", money(total))
    w = [max(len(x[i]) for x in table + [head, foot]) for i in range(3)]

    def fmt(row):
        return " | ".join([row[0].ljust(w[0]), row[1].ljust(w[1]), row[2].rjust(w[2])])

    sep = "-+-".join("-" * x for x in w)
    out = [fmt(head), sep] + [fmt(r) for r in table] + [sep, fmt(foot)]
    print("\n".join(out))


main()
