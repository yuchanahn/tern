import sys

tok = sys.stdin.read().split()
W = int(tok[0])
words = tok[1:]
out = []
i = 0
n = len(words)
while i < n:
    j = i + 1
    length = len(words[i])
    while j < n and length + 1 + len(words[j]) <= W:
        length += 1 + len(words[j])
        j += 1
    line = words[i:j]
    if j == n or len(line) == 1:
        s = ' '.join(line).ljust(W)
    else:
        gaps = len(line) - 1
        q, r = divmod(W - sum(len(w) for w in line), gaps)
        s = ''
        for k, w in enumerate(line[:-1]):
            s += w + ' ' * (q + (1 if k < r else 0))
        s += line[-1]
    out.append('|' + s + '|')
    i = j
if out:
    print('\n'.join(out))
