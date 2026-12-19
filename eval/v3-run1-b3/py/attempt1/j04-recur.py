import sys
import calendar
from datetime import date, timedelta

WD = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def parse_date(s):
    y, m, d = s.split("-")
    return date(int(y), int(m), int(d))


def main():
    lines = sys.stdin.read().split("\n")
    a_str, b_str = lines[0].split()
    A, B = parse_date(a_str), parse_date(b_str)
    occ = []
    for line in lines[1:]:
        f = line.split()
        if not f:
            continue
        name, start, kind = f[0], parse_date(f[1]), f[2]
        if kind == "every":
            n = int(f[3][:-1])
            gap = (A - start).days
            k = 0 if gap <= 0 else (gap + n - 1) // n
            d = start.toordinal() + k * n
            end = B.toordinal()
            while d <= end:
                occ.append((d, name))
                d += n
        elif kind == "monthly":
            y, m = start.year, start.month
            if (A.year, A.month) > (y, m):
                y, m = A.year, A.month
            while (y, m) <= (B.year, B.month):
                day = min(start.day, calendar.monthrange(y, m)[1])
                dt = date(y, m, day)
                if A <= dt <= B and dt >= start:
                    occ.append((dt.toordinal(), name))
                m += 1
                if m == 13:
                    y, m = y + 1, 1
        elif kind == "weekly":
            first = max(start, A)
            for wd in set(f[3].split(",")):
                target = WD.index(wd)
                d = first + timedelta(days=(target - first.weekday()) % 7)
                o = d.toordinal()
                end = B.toordinal()
                while o <= end:
                    occ.append((o, name))
                    o += 7
    occ.sort()
    out = []
    for o, name in occ:
        dt = date.fromordinal(o)
        out.append("%04d-%02d-%02d %s %s" % (dt.year, dt.month, dt.day, name, WD[dt.weekday()]))
    if out:
        sys.stdout.write("\n".join(out) + "\n")


main()
