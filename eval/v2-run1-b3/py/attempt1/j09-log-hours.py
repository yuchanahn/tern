import sys

DIG = set("0123456789")
PAT = "dddd-dd-ddTdd:dd:dd+dd:dd"
LV = {"INFO", "WARN", "ERROR"}


def leap(y):
    return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)


def mlen(y, m):
    if m == 2:
        return 29 if leap(y) else 28
    return [31, 0, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1]


def days_from_civil(y, m, d):
    y -= m <= 2
    era = y // 400
    yoe = y - era * 400
    doy = (153 * (m + (-3 if m > 2 else 9)) + 2) // 5 + d - 1
    doe = yoe * 365 + yoe // 4 - yoe // 100 + doy
    return era * 146097 + doe - 719468


def civil_from_days(z):
    z += 719468
    era = z // 146097
    doe = z - era * 146097
    yoe = (doe - doe // 1460 + doe // 36524 - doe // 146096) // 365
    y = yoe + era * 400
    doy = doe - (365 * yoe + yoe // 4 - yoe // 100)
    mp = (5 * doy + 2) // 153
    d = doy - (153 * mp + 2) // 5 + 1
    m = mp + (3 if mp < 10 else -9)
    return y + (m <= 2), m, d


def parse(ln):
    f = ln.split(" ")
    if len(f) < 2:
        return None
    ts, lv = f[0], f[1]
    if lv not in LV or len(ts) != 25:
        return None
    for c, k in zip(ts, PAT):
        if k == "d":
            if c not in DIG:
                return None
        elif k == "+":
            if c not in "+-":
                return None
        elif c != k:
            return None
    y, mo, d = int(ts[0:4]), int(ts[5:7]), int(ts[8:10])
    hh, mi, ss = int(ts[11:13]), int(ts[14:16]), int(ts[17:19])
    oh, om = int(ts[20:22]), int(ts[23:25])
    if not (1 <= mo <= 12 and 1 <= d <= mlen(y, mo)):
        return None
    if hh > 23 or mi > 59 or ss > 59 or oh > 23 or om > 59:
        return None
    sg = 1 if ts[19] == "+" else -1
    t = days_from_civil(y, mo, d) * 1440 + hh * 60 + mi - sg * (oh * 60 + om)
    return t // 60, lv


tot = bad = 0
cnt = {}
for ln in sys.stdin.buffer.read().decode("utf-8", "replace").split("\n"):
    if ln.strip() == "":
        continue
    tot += 1
    r = parse(ln)
    if r is None:
        bad += 1
    elif r[1] == "ERROR":
        cnt[r[0]] = cnt.get(r[0], 0) + 1

out = [f"{tot} {bad}"]
for h in sorted(cnt):
    y, m, d = civil_from_days(h // 24)
    out.append("%04d-%02d-%02d %02d %d" % (y, m, d, h % 24, cnt[h]))
print("\n".join(out))
