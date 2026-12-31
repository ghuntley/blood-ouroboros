"""Repeat one Xin handoff with a source length previously associated with stalls."""
from blocks import D,wrap
from test import command,sha
from concurrent.futures import ThreadPoolExecutor
import subprocess
n=293781
payload=('0123456789abcdefX'*18000)[:n-len(wrap['xin'](''))]
src=wrap['xin'](payload).encode()
assert len(src)==n
def exercise(i):
    p=subprocess.run(command('xin'),input=src,capture_output=True,timeout=10,check=True)
    if p.stdout!=payload.encode():raise ValueError(i)
    return 1
with ThreadPoolExecutor(4) as pool:
    print('PASS',sum(pool.map(exercise,range(100))),n,sha(src),sha(payload.encode()))
