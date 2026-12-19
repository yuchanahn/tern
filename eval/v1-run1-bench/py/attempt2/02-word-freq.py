import re
import sys
from collections import Counter

words = re.findall(r'[a-z]+', sys.stdin.read().lower())
cnt = Counter(words)
items = sorted(cnt.items(), key=lambda p: (-p[1], p[0]))
if items:
    print('\n'.join(f"{w} {c}" for w, c in items))
