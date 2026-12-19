import sys

DIGITS = set("0123456789")
LETTERS = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")


def digits(s):
    return len(s) > 0 and all(c in DIGITS for c in s)


def days_in_month(y, m):
    if m == 2:
        return 29 if (y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)) else 28
    return 30 if m in (4, 6, 9, 11) else 31


def valid_date(s):
    if len(s) != 10 or s[4] != "-" or s[7] != "-":
        return False
    if not (digits(s[:4]) and digits(s[5:7]) and digits(s[8:])):
        return False
    y, m, d = int(s[:4]), int(s[5:7]), int(s[8:])
    return y >= 1000 and 1 <= m <= 12 and 1 <= d <= days_in_month(y, m)


def valid_account(s):
    return len(s) > 0 and s[0] in LETTERS and all(c in LETTERS or c in DIGITS or c == "_" for c in s)


def valid_amount(s):
    return digits(s[1:] if s.startswith("-") else s)


def main():
    if hasattr(sys, "set_int_max_str_digits"):
        sys.set_int_max_str_digits(0)
    totals = {}
    counts = {}
    invalid = []
    for no, line in enumerate(sys.stdin.read().split("\n"), 1):
        f = line.split()
        if not f:
            continue
        if len(f) == 3 and valid_date(f[0]) and valid_account(f[1]) and valid_amount(f[2]):
            totals[f[1]] = totals.get(f[1], 0) + int(f[2])
            counts[f[1]] = counts.get(f[1], 0) + 1
        else:
            invalid.append(no)
    out = ["%s %d %d" % (a, totals[a], counts[a]) for a in sorted(totals)]
    out.append("invalid: " + (" ".join(map(str, invalid)) if invalid else "none"))
    print("\n".join(out))


main()
