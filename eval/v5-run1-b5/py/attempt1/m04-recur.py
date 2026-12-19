import sys
from bisect import bisect_left, bisect_right
from datetime import date
from calendar import monthrange

WEEKDAYS = {'Mon': 0, 'Tue': 1, 'Wed': 2, 'Thu': 3, 'Fri': 4, 'Sat': 5, 'Sun': 6}


def parse_date(s):
    y, m, d = s.split('-')
    return date(int(y), int(m), int(d)).toordinal()


def show(o):
    return date.fromordinal(o).isoformat()


LIMIT = parse_date('2099-12-31')


def months(start, n):
    d = date.fromordinal(start)
    idx = d.year * 12 + d.month - 1
    while True:
        y, m0 = divmod(idx, 12)
        if y > 2099:
            return
        yield y, m0 + 1
        idx += n


def generate(start, rule, end):
    kind = rule[0]
    n = int(rule[1])
    if kind == 'daily':
        o = start
        while o <= end:
            yield o
            o += n
    elif kind == 'weekly':
        days = sorted(set(WEEKDAYS[x] for x in rule[2].split(',')))
        monday = start - date.fromordinal(start).weekday()
        while monday <= end:
            for wd in days:
                o = monday + wd
                if o < start:
                    continue
                if o > end:
                    return
                yield o
            monday += 7 * n
    elif kind == 'monthly':
        mode = rule[2]
        for y, m in months(start, n):
            last = monthrange(y, m)[1]
            if mode == 'day':
                d = int(rule[3])
                if d > last:
                    continue
            elif mode == 'last':
                wd = WEEKDAYS[rule[3]]
                d = last - (date(y, m, last).weekday() - wd) % 7
            else:  # nth
                k = int(rule[3])
                wd = WEEKDAYS[rule[4]]
                first = date(y, m, 1).weekday()
                d = 1 + (wd - first) % 7 + 7 * (k - 1)
                if d > last:
                    continue
            o = date(y, m, d).toordinal()
            if o > end:
                return
            if o >= start:
                yield o
    elif kind == 'yearly':
        sd = date.fromordinal(start)
        y = sd.year
        while y <= 2099:
            if sd.month == 2 and sd.day == 29 and monthrange(y, 2)[1] < 29:
                y += n
                continue
            o = date(y, sd.month, sd.day).toordinal()
            if o > end:
                return
            yield o
            y += n


RULE_LEN = {'daily': 2, 'weekly': 3, 'yearly': 2}


def main():
    lines = sys.stdin.read().split('\n')
    events = {}
    by_day = {}
    i = 0
    while i < len(lines) and lines[i].strip() != '---':
        parts = lines[i].split()
        i += 1
        if not parts:
            continue
        name = parts[0]
        start = parse_date(parts[1])
        kind = parts[2]
        if kind == 'monthly':
            rlen = 5 if parts[4] == 'nth' else 4
        else:
            rlen = RULE_LEN[kind]
        rule = parts[2:2 + rlen]
        opts = parts[2 + rlen:]
        end = LIMIT
        count = None
        excl = set()
        j = 0
        while j + 1 < len(opts):
            key, val = opts[j], opts[j + 1]
            j += 2
            if key == 'until':
                end = min(end, parse_date(val))
            elif key == 'count':
                count = int(val)
            elif key == 'except':
                excl.update(parse_date(x) for x in val.split(','))
        dates = []
        produced = 0
        for o in generate(start, rule, end):
            if count is not None and produced >= count:
                break
            produced += 1
            if o not in excl:
                dates.append(o)
        events[name] = dates
        for o in dates:
            by_day.setdefault(o, []).append(name)

    busy_days = sorted(by_day)
    out = []
    for line in lines[i + 1:]:
        q = line.split()
        if not q:
            continue
        cmd = q[0]
        if cmd in ('list', 'count'):
            if q[1] not in events:
                out.append('unknown')
                continue
            lst = events[q[1]]
            a = bisect_left(lst, parse_date(q[2]))
            b = bisect_right(lst, parse_date(q[3]))
            if cmd == 'count':
                out.append(str(max(0, b - a)))
            else:
                sel = lst[a:b]
                out.append(' '.join(show(o) for o in sel) if sel else 'none')
        elif cmd == 'next':
            k = bisect_left(busy_days, parse_date(q[1]))
            if k == len(busy_days):
                out.append('none')
            else:
                o = busy_days[k]
                out.append(show(o) + ' ' + ' '.join(sorted(by_day[o])))
        elif cmd == 'busy':
            a = bisect_left(busy_days, parse_date(q[1]))
            b = bisect_right(busy_days, parse_date(q[2]))
            out.append(str(max(0, b - a)))
    sys.stdout.write(''.join(s + '\n' for s in out))


main()
