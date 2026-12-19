import sys
from datetime import date
from calendar import monthrange

WD = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def od(s):
    y, m, d = map(int, s.split("-"))
    return date(y, m, d).toordinal()


lines = sys.stdin.read().split("\n")
a, b = lines[0].split()
A, B = od(a), od(b)
ad, bd = date.fromordinal(A), date.fromordinal(B)
ev = []
for ln in lines[1:]:
    t = ln.split()
    if not t:
        continue
    name, st, kind = t[0], od(t[1]), t[2]
    if kind == "every":
        n = int(t[3][:-1])
        k = st if st >= A else st + (A - st + n - 1) // n * n
        while k <= B:
            ev.append((k, name))
            k += n
    elif kind == "monthly":
        sd = date.fromordinal(st)
        day = sd.day
        mi = max(sd.year * 12 + sd.month - 1, ad.year * 12 + ad.month - 1)
        end = bd.year * 12 + bd.month - 1
        while mi <= end:
            y, m = divmod(mi, 12)
            m += 1
            o = date(y, m, min(day, monthrange(y, m)[1])).toordinal()
            if A <= o <= B:
                ev.append((o, name))
            mi += 1
    else:
        wds = {WD.index(x) for x in t[3].split(",")}
        s0 = max(st, A)
        w0 = date.fromordinal(s0).weekday()
        for w in wds:
            k = s0 + (w - w0) % 7
            while k <= B:
                ev.append((k, name))
                k += 7

ev.sort()
out = []
for o, name in ev:
    d = date.fromordinal(o)
    out.append(f"{d.isoformat()} {name} {WD[d.weekday()]}")
if out:
    print("\n".join(out))
