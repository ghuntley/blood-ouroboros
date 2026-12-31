"""Audit ledger continuity and 2-lap byte-exact Blood recovery for final9502."""
import hashlib
import json
import sys
from pathlib import Path as P

here = P(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1] / 'surge' / 'plus' / 'build'))
import blocks

mode = sys.argv[1]
assert mode in ('full', 'core')
seed = (here / f'{mode}.blood').read_bytes()
sig = lambda b: [len(b), hashlib.sha256(b).hexdigest()]
initial = sig(seed)
directory = here / (mode + '-' + initial[1][:16])
ledger = directory / 'ledger.jsonl'
groups = blocks.order(mode == 'full')
route = [
    (i, k)
    for i, (_, g) in enumerate(groups)
    for k in (g + ' ' + (groups[i + 1][0] if i + 1 < len(groups) else 'grass brainfuck')).split()
]
assert len(route) == len({k for _, k in route}) == (9502 if mode == 'full' else 9492)
prev = initial
lines = ledger.read_bytes().splitlines(keepends=True)
if lines and not lines[-1].endswith(b'\n'):
    lines.pop()
assert len(lines) <= len(route) * 2
for n, l in enumerate(lines):
    r = json.loads(l)
    lap, i = divmod(n, len(route))
    assert r[:4] == [lap + 1, route[i][0], i, route[i][1]], n
    assert r[4:6] == prev and len(bytes.fromhex(r[7])) == 32 and r[6] > 0, n
    prev = r[6:8]
    if i + 1 == len(route):
        assert prev == initial
        assert (directory / f'lap{lap + 1}.blood').read_bytes() == seed
print('PASS ledger continuity', mode, len(lines), 'of', len(route) * 2, 'verified laps', len(lines) // len(route))
if len(lines) < len(route) * 2:
    print('Next', route[len(lines) % len(route)])
