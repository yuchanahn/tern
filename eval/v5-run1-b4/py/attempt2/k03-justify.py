import sys


def justify(words, width):
    if len(words) == 1:
        return words[0]
    gaps = len(words) - 1
    spaces = width - sum(len(w) for w in words)
    base, extra = divmod(spaces, gaps)
    parts = []
    for i, w in enumerate(words):
        parts.append(w)
        if i < gaps:
            parts.append(' ' * (base + (1 if i < extra else 0)))
    return ''.join(parts)


def layout(words, width):
    finished = []
    line = []
    length = 0
    for word in words:
        while True:
            if not line:
                if len(word) <= width:
                    line = [word]
                    length = len(word)
                    break
                finished.append([word[:width - 1] + '-'])
                word = word[width - 1:]
            elif length + 1 + len(word) <= width:
                line.append(word)
                length += 1 + len(word)
                break
            else:
                finished.append(line)
                line = []
                length = 0
    out = [justify(l, width) for l in finished]
    if line:
        out.append(' '.join(line))
    return out


def main():
    lines = sys.stdin.read().split('\n')
    width = int(lines[0].strip())
    paragraphs = []
    current = []
    for raw in lines[1:]:
        raw = raw.rstrip('\r')
        words = [w for w in raw.split(' ') if w]
        if not words:
            if current:
                paragraphs.append(current)
                current = []
        else:
            current.extend(words)
    if current:
        paragraphs.append(current)
    blocks = ['\n'.join(layout(p, width)) for p in paragraphs]
    if blocks:
        sys.stdout.write('\n\n'.join(blocks) + '\n')


main()
