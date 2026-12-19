import sys, re

ONES = ['', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten',
        'eleven', 'twelve', 'thirteen', 'fourteen', 'fifteen', 'sixteen', 'seventeen',
        'eighteen', 'nineteen']
TENS = ['', '', 'twenty', 'thirty', 'forty', 'fifty', 'sixty', 'seventy', 'eighty', 'ninety']
SCALES = ['', 'thousand', 'million', 'billion', 'trillion', 'quadrillion']
LIMIT = 10 ** 18

SMALL = {}
for i in range(1, 20):
    SMALL[ONES[i]] = i
for t in range(2, 10):
    SMALL[TENS[t]] = t * 10
SCALE_VAL = {SCALES[k]: 1000 ** k for k in range(1, len(SCALES))}


def group_words(n):
    parts = []
    if n >= 100:
        parts.append(ONES[n // 100])
        parts.append('hundred')
    r = n % 100
    if r:
        if r < 20:
            parts.append(ONES[r])
        else:
            w = TENS[r // 10]
            if r % 10:
                w += '-' + ONES[r % 10]
            parts.append(w)
    return parts


def to_words(v):
    if v == 0:
        return 'zero'
    if v < 0:
        return 'minus ' + to_words(-v)
    groups = []
    k = 0
    while v:
        v, g = divmod(v, 1000)
        if g:
            ws = group_words(g)
            if SCALES[k]:
                ws.append(SCALES[k])
            groups.append(' '.join(ws))
        k += 1
    return ' '.join(reversed(groups))


def from_words(line):
    toks = line.split(' ')
    neg = False
    if toks and toks[0] == 'minus':
        neg = True
        toks = toks[1:]
    if toks == ['zero']:
        return 0
    total = 0
    group = 0
    for tok in toks:
        if tok in SMALL:
            group += SMALL[tok]
        elif '-' in tok:
            a, _, b = tok.partition('-')
            if a not in SMALL or b not in SMALL:
                return None
            group += SMALL[a] + SMALL[b]
        elif tok == 'hundred':
            group *= 100
        elif tok in SCALE_VAL:
            total += group * SCALE_VAL[tok]
            group = 0
        else:
            return None
    total += group
    return -total if neg else total


def solve(line):
    if re.fullmatch(r'-?[0-9]+', line):
        v = int(line)
        if abs(v) >= LIMIT:
            return 'invalid'
        return to_words(v)
    v = from_words(line)
    if v is None or abs(v) >= LIMIT:
        return 'invalid'
    if to_words(v) != line:
        return 'invalid'
    return str(v)


def main():
    lines = sys.stdin.read().split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    sys.stdout.write(''.join(solve(l) + '\n' for l in lines))


main()
