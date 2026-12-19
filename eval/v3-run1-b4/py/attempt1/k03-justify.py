import sys


def main():
    lines = sys.stdin.read().split("\n")
    W = int(lines[0].strip())
    paragraphs = []
    current = []
    for line in lines[1:]:
        words = [w for w in line.split(" ") if w]
        if not words:
            if current:
                paragraphs.append(current)
            current = []
        else:
            current.extend(words)
    if current:
        paragraphs.append(current)

    def wrap(words):
        result = []
        line = []
        length = 0
        for word in words:
            while True:
                if not line:
                    if len(word) <= W:
                        line = [word]
                        length = len(word)
                        break
                    result.append([word[:W - 1] + "-"])
                    word = word[W - 1:]
                elif length + 1 + len(word) <= W:
                    line.append(word)
                    length += 1 + len(word)
                    break
                else:
                    result.append(line)
                    line = []
                    length = 0
        if line:
            result.append(line)
        return result

    def justify(words):
        if len(words) < 2:
            return " ".join(words)
        spaces = W - sum(len(w) for w in words)
        gaps = len(words) - 1
        base, extra = divmod(spaces, gaps)
        parts = []
        for i, w in enumerate(words):
            parts.append(w)
            if i < gaps:
                parts.append(" " * (base + (1 if i < extra else 0)))
        return "".join(parts)

    blocks = []
    for para in paragraphs:
        rows = wrap(para)
        text = []
        for i, row in enumerate(rows):
            text.append(" ".join(row) if i == len(rows) - 1 else justify(row))
        blocks.append("\n".join(text))
    if blocks:
        sys.stdout.write("\n\n".join(blocks) + "\n")


main()
