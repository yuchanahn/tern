import sys

lines = sys.stdin.read().split('\n')
k = int(lines[0]) % 26
text = lines[1] if len(lines) > 1 else ''


def shift(c):
    if 'a' <= c <= 'z':
        return chr((ord(c) - 97 + k) % 26 + 97)
    if 'A' <= c <= 'Z':
        return chr((ord(c) - 65 + k) % 26 + 65)
    return c


sys.stdout.write(''.join(shift(c) for c in text) + '\n')
