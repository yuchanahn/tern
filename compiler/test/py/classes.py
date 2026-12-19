from dataclasses import dataclass, field
from fractions import Fraction
from typing import List
import heapq

class Vec:
    def __init__(self, x, y):
        self.x = x
        self.y = y
    def __add__(self, o):
        return Vec(self.x + o.x, self.y + o.y)
    def __repr__(self):
        return f"Vec({self.x}, {self.y})"
    def norm2(self):
        return self.x * self.x + self.y * self.y
    @property
    def count(self):
        return 2

class V3(Vec):
    def __init__(self, x, y, z):
        super().__init__(x, y)
        self.z = z
    def norm2(self):
        return super().norm2() + self.z ** 2

@dataclass(order=True)
class Job:
    pri: int
    name: str = "x"
    tags: List[str] = field(default_factory=list)

class CalcError(Exception):
    def __init__(self, code, msg="bad"):
        super().__init__(msg)
        self.code = code

class Stack:
    LIMIT = 3
    def __init__(self):
        self.items = []
    def push(self, x):
        if len(self.items) >= Stack.LIMIT:
            raise CalcError(7)
        self.items.append(x)
    def __len__(self):
        return len(self.items)
    @staticmethod
    def make():
        return Stack()

a = Vec(1, 2) + Vec(3, 4)
print(a, a.norm2(), a.count, [a])
v = V3(1, 2, 3)
print(v.norm2(), v.x, isinstance(v, Vec), type(v).__name__)
js = [Job(3, "c"), Job(1, "a"), Job(2)]
js.sort()
print(js[0], js[0] == Job(1, "a"), js[2].tags)
h = []
for j in js: heapq.heappush(h, j)
print(heapq.heappop(h).name)
s = Stack.make()
try:
    for i in range(5): s.push(i)
except CalcError as e:
    print("err", e.code, e, len(s), e.args)
f = Fraction(1, 3) + Fraction(1, 6)
print(f, repr(f), f * 2, f == Fraction(1, 2), f + 1, float(f), Fraction("0.25"), f.numerator, f.denominator, Fraction(7, 3) // 1, round(Fraction(5, 2)))
xs = [1, 2]
xs.count(1)
s.items.append(9)
print(xs.count(1), s.items)
def gen(n):
    for i in range(n):
        if i == 3:
            return
        yield i * i
    yield 100
print(list(gen(2)), sum(gen(10)))
x = 5
x |= 2
x <<= 1
print(x)
class E2(Exception): pass
try:
    raise E2("boom")
except E2 as e:
    print("e2", e)
try:
    raise CalcError(3, "deep")
except Exception as e:
    print(type(e).__name__, str(e), e.code)
raise CalcError(1, "uncaught")
