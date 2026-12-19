import sys

t = sys.stdin.read().split()
r, c = int(t[0]), int(t[1])
m = t[2:]
out = []
top, bot, left, right = 0, r - 1, 0, c - 1
while top <= bot and left <= right:
    for j in range(left, right + 1):
        out.append(m[top * c + j])
    for i in range(top + 1, bot + 1):
        out.append(m[i * c + right])
    if top < bot:
        for j in range(right - 1, left - 1, -1):
            out.append(m[bot * c + j])
    if left < right:
        for i in range(bot - 1, top, -1):
            out.append(m[i * c + left])
    top += 1
    bot -= 1
    left += 1
    right -= 1
print(" ".join(out))
