"""Token counter: legacy Claude BPE tokenizer (bundled in anthropic SDK 0.34.2, ~65k vocab).
Current Claude tokenizers are not public; this is a real BPE used as a proxy."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vendor'))  # vendored tokenizers 0.21.4
from tokenizers import Tokenizer
_T = Tokenizer.from_file(os.path.join(os.path.dirname(__file__), 'claude_legacy_tokenizer.json'))
def count(s): return len(_T.encode(s).ids)
def toks(s): return _T.encode(s).tokens
if __name__ == '__main__':
    for p in sys.argv[1:]:
        print(count(open(p).read()), p)
