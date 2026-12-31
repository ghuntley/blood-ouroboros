"""Exercise a subroutine for every ASCII value and compare the old bit emitter."""
from test import R, run, sha
from bitlangs import inter
source=(R/'build/anchors/rapyd.in').read_text()
for payload in [bytes(range(128)),b'A\x00B\x7f\n',b'0123456789abcdef'*42]:
    # The decoder includes its table between the two fragments.
    d='X'*30+payload.hex()+'X'
    expected=payload+d.encode()
    p=run('rapyd',source.replace('__INSERT_TABLE__',d).encode())
    old=inter(expected.decode()).encode()
    if run('intercal',p)!=expected or run('intercal',old)!=expected:
        raise RuntimeError('INTERCAL mismatch')
    print('PASS',len(payload),len(p),len(old),sha(expected))
