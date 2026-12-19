"""Where do tokens go? Lexical attribution of evaluator solutions (final attempt per problem)."""
import sys, os, re, glob, collections
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
from tok import _T
ROOT = os.path.join(os.path.dirname(__file__), '..', 'eval')
RUNS = ['v2-run1-b2', 'v2-run1-b3', 'v3-run1-b4', 'v3-run1-b3']
KW = set('if elif else for while in not and or ret return def next continue break memo true false nil None True False lambda import from fail print IN'.split())
LEX = re.compile(r'''(?P<str>"(?:[^"\\\n]|\\.)*"|'(?:[^'\\\n]|\\.)*')|(?P<cmt>\#[^\n]*)|(?P<ind>\n[ \t]*)|(?P<num>\d[\d_.]*)|(?P<id>[A-Za-z_]\w*)|(?P<sp>[ \t]+)|(?P<op>\S)''')
def final(run, lang):
    out = {}
    for f in sorted(glob.glob(f'{ROOT}/{run}/{lang}/attempt*/*')):
        out[os.path.basename(f).rsplit('.', 1)[0]] = f   # later attempts overwrite
    return out
def classify(src):
    spans = []
    for m in LEX.finditer(src):
        k = m.lastgroup; t = m.group()
        if k == 'id': k = 'kw' if t in KW else 'id'
        spans.append((m.start(), m.end(), k, t))
    enc = _T.encode(src); cnt = collections.Counter(); words = collections.Counter()
    j = 0
    for (a, b) in enc.offsets:
        while j < len(spans) - 1 and spans[j][1] <= b - 1: j += 1
        k = spans[j][2] if spans else 'op'
        cnt[k] += 1
        if k in ('kw', 'id', 'op'): words[(k, spans[j][3])] += 1
    return cnt, words
for lang in ('tern', 'py'):
    tot = collections.Counter(); W = collections.Counter(); n = 0
    for run in RUNS:
        for name, f in final(run, lang).items():
            c, w = classify(open(f).read()); tot += c; W += w; n += 1
    s = sum(tot.values())
    print(f'== {lang}: {n} files, {s} tokens')
    for k, v in tot.most_common(): print(f'  {k:4} {v:6} {100*v/s:5.1f}%')
    print('  top kw/op/id:', ', '.join(f'{t}={c}' for (k, t), c in W.most_common(40)))
