"""Consume only the previous guest's stdout. All slot checks are comparisons, never restarts."""
from pathlib import Path
import json
import sys
import time

home = Path(__file__).resolve().parent
plus_build = home.parents[1] / 'surge' / 'plus' / 'build'
arc = home.parents[1] / 'arc538'
sky = home.parents[1] / 'sky580'
sys.path.insert(0, str(plus_build))

from test import run, G, sha, command, call
import blocks
from slotcodec import decode

mode = sys.argv[1]
assert __debug__ and mode in ('full', 'core')
groups = blocks.order(mode == 'full')
seed = (home / f'{mode}.blood').read_bytes()
table = (home / f'{mode}.table').read_text()
slots = table.split('X')
assert len(slots) == 2 * len(groups)


def check_slot(i):
    k = groups[i][1].split()[0]
    return decode(i, slots[2 * i]) + blocks.java_table(table, k).encode() + decode(i, slots[2 * i + 1])


ids = [
    s.split() + (groups[i + 1][0].split() if i + 1 < len(groups) else ['grass', 'brainfuck'])
    for i, (_, s) in enumerate(groups)
]
allids = sum(ids, [])
assert len(allids) == len(set(allids)) == (9502 if mode == 'full' else 9492)
assert set(allids) <= G.keys() and allids[0] == 'blood'

overrides = {
    'probably': 'fixprobably',
    'ecnart': 'fixecnart/tools',
    'osakapy': 'osakafix',
    'abrvalg': 'abr',
    'markovskiy': 'markov',
    'juicylang': 'juice/fast',
    'phd': 'phd',
}
replacements = {
    'octave': 'fixoctave/goteamamoctave.wasm',
    'askane': 'fixaskane/teamrustjh.wasm',
    'jackass': 'fixjackass/spr52062a.wasm',
    'oolang': 'fixoolang/oolang.wasm',
    'sevra': 'sevra/teamrusthv.wasm',
}


def execute(k, data):
    if k in replacements:
        cmd = command(k)
        cmd[3] = str(arc / replacements[k])
        return call(cmd, data)
    if k == 'islisp':
        cmd = command(k)
        assert cmd[3].endswith('/goteamafislisp.wasm')
        cmd[3] = str(sky / 'irisfast' / 'goteamafislisp.wasm')
        return call(cmd, data)
    if k == 'elo':
        cmd = command(k)
        cmd[3:3] = ['--stack-size', '16777216']
        return call(cmd, data)
    if k == 'pig29':
        cmd = command(k)
        idx = cmd.index('--volume') + 1
        assert cmd[idx].endswith('/tools:/tools')
        cmd[idx] = str(sky / 'sym' / 'tools') + ':/tools'
        return call(cmd, data)
    if k in overrides:
        cmd = command(k)
        i = cmd.index('--volume') + 1
        assert cmd[i].endswith('/tools:/tools')
        cmd[i] = str(arc / overrides[k]) + ':/tools'
        return call(cmd, data)
    return run(k, data)


dst = home / (mode + '-' + sha(seed)[:16])
dst.mkdir(exist_ok=False)
data = seed
with (dst / 'ledger.jsonl').open('x') as f:
    for lap in [1, 2]:
        index = 0
        for g, route in enumerate(ids):
            for k in route:
                t = time.monotonic()
                try:
                    if k == route[0]:
                        assert data == check_slot(g), ('slot mismatch', g, k, len(data), len(check_slot(g)))
                    out = execute(k, data)
                except BaseException:
                    print('FAIL', lap, g, index, k, len(data), sha(data), flush=True)
                    (dst / 'failure.src').write_bytes(data)
                    raise
                print(
                    json.dumps([lap, g, index, k, len(data), sha(data), len(out), sha(out), round(time.monotonic() - t, 3)]),
                    file=f,
                    flush=True,
                )
                data = out
                index += 1
            print('GROUP', lap, g, index, len(data), sha(data), flush=True)
        (dst / f'lap{lap}.blood').write_bytes(data)
        assert data == seed
        print('PASS lap', lap, index, sha(data), flush=True)
