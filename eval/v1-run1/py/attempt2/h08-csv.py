import sys


def parse(line):
    fields = []
    i = 0
    n = len(line)
    while True:
        if i < n and line[i] == '"':
            i += 1
            buf = []
            while i < n:
                if line[i] == '"':
                    if i + 1 < n and line[i + 1] == '"':
                        buf.append('"')
                        i += 2
                    else:
                        i += 1
                        break
                else:
                    buf.append(line[i])
                    i += 1
            fields.append(''.join(buf))
            if i < n and line[i] == ',':
                i += 1
            else:
                break
        else:
            j = line.find(',', i)
            if j < 0:
                fields.append(line[i:])
                break
            fields.append(line[i:j])
            i = j + 1
    return fields


text = sys.stdin.read()
recs = text.split('\n')
if recs and recs[-1] == '':
    recs.pop()
out = []
for line in recs:
    fs = parse(line)
    best = fs[0]
    for f in fs:
        if len(f) > len(best):
            best = f
    out.append(f"{len(fs)} [{best}]")
sys.stdout.write('\n'.join(out) + ('\n' if out else ''))
