import re
import sys
from collections import Counter

text = sys.stdin.read()
# only ASCII letters form words; lowercase each word
words = [w.lower() for w in re.findall(r"[A-Za-z]+", text)]
cnt = Counter(words)
items = sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))
if items:
    sys.stdout.write("\n".join(f"{w} {c}" for w, c in items) + "\n")
