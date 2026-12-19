import sys


def main():
    s = sys.stdin.buffer.read().decode("utf-8")
    records = []
    fields = []
    buf = []
    in_q = False
    started = False  # anything seen in the current record
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if in_q:
            if c == '"':
                if i + 1 < n and s[i + 1] == '"':
                    buf.append('"')
                    i += 2
                    continue
                in_q = False
            else:
                buf.append(c)
            i += 1
            continue
        if c == '"':
            in_q = True
            started = True
        elif c == ",":
            fields.append("".join(buf))
            buf = []
            started = True
        elif c == "\n":
            if started:
                fields.append("".join(buf))
                records.append(fields)
            fields = []
            buf = []
            started = False
        else:
            buf.append(c)
            started = True
        i += 1
    if started:
        fields.append("".join(buf))
        records.append(fields)
    out = [str(len(records))]
    for r in records:
        out.append(" | ".join(f.replace("\\", "\\\\").replace("\n", "\\n") for f in r))
    sys.stdout.buffer.write(("\n".join(out) + "\n").encode("utf-8"))


main()
