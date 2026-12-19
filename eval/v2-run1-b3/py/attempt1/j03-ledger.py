import sys

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

DIG = set("0123456789")
LET = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")


def isdig(t):
    return len(t) > 0 and all(c in DIG for c in t)


def leap(y):
    return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)


def mdays(y, m):
    if m == 2:
        return 29 if leap(y) else 28
    return [31, 0, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1]


def okdate(d):
    if len(d) != 10 or d[4] != "-" or d[7] != "-":
        return False
    ys, ms, ds = d[0:4], d[5:7], d[8:10]
    if not (isdig(ys) and isdig(ms) and isdig(ds)):
        return False
    y, m, dy = int(ys), int(ms), int(ds)
    return y >= 1000 and 1 <= m <= 12 and 1 <= dy <= mdays(y, m)


def okacc(a):
    return len(a) > 0 and a[0] in LET and all(c in LET or c in DIG or c == "_" for c in a)


def okamt(a):
    return isdig(a[1:] if a.startswith("-") else a)


tot = {}
cnt = {}
bad = []
data = sys.stdin.buffer.read().decode("utf-8", "replace")
for i, ln in enumerate(data.split("\n")):
    if ln.strip() == "":
        continue
    f = [x for x in ln.replace("\t", " ").split(" ") if x != ""]
    if len(f) == 3 and okdate(f[0]) and okacc(f[1]) and okamt(f[2]):
        tot[f[1]] = tot.get(f[1], 0) + int(f[2])
        cnt[f[1]] = cnt.get(f[1], 0) + 1
    else:
        bad.append(i + 1)

out = []
for a in sorted(tot):
    out.append(f"{a} {tot[a]} {cnt[a]}")
out.append("invalid: " + (" ".join(map(str, bad)) if bad else "none"))
print("\n".join(out))
