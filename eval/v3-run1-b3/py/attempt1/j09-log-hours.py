import sys
import re
from datetime import datetime, timedelta

TS = re.compile(r'([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})([+-])([0-9]{2}):([0-9]{2})')
LEVELS = {"INFO", "WARN", "ERROR"}


def parse(line):
    parts = line.split(" ", 2)
    if len(parts) < 2 or parts[1] not in LEVELS:
        return None
    m = TS.fullmatch(parts[0])
    if not m:
        return None
    y, mo, d, h, mi, s, sign, oh, om = m.groups()
    try:
        local = datetime(int(y), int(mo), int(d), int(h), int(mi), int(s))
    except ValueError:
        return None
    oh, om = int(oh), int(om)
    if oh > 23 or om > 59:
        return None
    off = timedelta(hours=oh, minutes=om)
    utc = local - off if sign == "+" else local + off
    return parts[1], utc


def main():
    total = 0
    bad = 0
    hours = {}
    for line in sys.stdin.read().split("\n"):
        line = line.rstrip("\r")
        if not line.strip():
            continue
        total += 1
        r = parse(line)
        if r is None:
            bad += 1
        elif r[0] == "ERROR":
            key = r[1].replace(minute=0, second=0)
            hours[key] = hours.get(key, 0) + 1
    out = ["%d %d" % (total, bad)]
    for k in sorted(hours):
        out.append("%04d-%02d-%02d %02d %d" % (k.year, k.month, k.day, k.hour, hours[k]))
    print("\n".join(out))


main()
