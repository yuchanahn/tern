from __future__ import annotations
from typing import List, Optional
from collections import OrderedDict
import json
f(x) =
  if x > 0
    if x > 10
      "big"
    else
      "small"
  else
    "neg"
print(f(20), f(3), f(-1))
a = 0
b = 5
print(a or b ? "y" : "n", 1 + 2 if a else 9)
print("a \t b\n c".words)
print(json.loads('{"k": [1, 2]}')["k"][1], json('[3]')[0], json.dumps({"a": 1}))
g = () => 42
print(g())
try
  int("x")
except ValueError as e
  print("caught", e.args[0])
print(isinstance(3, int), type(3) == int, type("s").__name__, isinstance(3.0, (int, float)))
od = OrderedDict()
od["a"] = 1
od["b"] = 2
od.move_to_end("a")
print(list(od.keys()), od.popitem(last=False))
def h(xs: List[int], k: Optional[int] = None) -> int:
    return len(xs) + (k or 0)
print(h([1, 2], 3))
print(f"{a if a else b:>3}|")
