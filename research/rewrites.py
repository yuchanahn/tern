"""Mechanical rewrites of evaluator Tern solutions to estimate token savings of candidate notations."""
import sys, os, re, glob
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
from tok import count
from attrib import final, RUNS
files = [f for r in RUNS for f in final(r, 'tern').values()]
srcs = [open(f).read() for f in files]
base = sum(map(count, srcs))
def reindent(s, unit):
    out = []
    for ln in s.split('\n'):
        k = len(ln) - len(ln.lstrip(' '))
        out.append(unit * (k // 2) + ln.lstrip(' '))
    return '\n'.join(out)
def it_lambda(s):  # single-param lambda `x => e` -> `{e with x->it}`? measure: drop "x => " and rename x->it in body (approx: body to end of paren group)
    return re.sub(r'\b([a-z]\w*) => ', lambda m: '', s)  # upper bound: params removed, body unchanged
def nocomment(s): return re.sub(r'[ \t]*#[^\n]*', '', s)
def kw_short(s):  # ret->^, elif->|? : measure symbol keywords
    s = re.sub(r'\bret\b', '^', s); s = re.sub(r'\belif\b', 'ef', s); return s
def len_hash(s): return re.sub(r'\.len\b', '.n', s)
tests = {
 'indent 1 space': lambda s: reindent(s, ' '),
 'indent tab': lambda s: reindent(s, '\t'),
 'indent 4 spaces': lambda s: reindent(s, '    '),
 'implicit it-lambda (upper bound)': it_lambda,
 'no comments': nocomment,
 'ret->^ elif->ef': kw_short,
}
print(f'base {base} tokens in {len(srcs)} files (indent as written, mostly 2 spaces)')
for k, f in tests.items():
    t = sum(count(f(s)) for s in srcs)
    print(f'{k:36} {t:6}  {100*(t-base)/base:+5.1f}%')
print('lambdas:', sum(len(re.findall(r'\b[a-z]\w* => ', s)) for s in srcs))
