"""Exercise the real Python-to-Piet bridge with bytes including zeros and large jumps."""
from test import run,R,sha
from blocks import D
from random import Random
from ppm import piet
source=(R/'build/anchors/python.in').read_text()
random=Random(1024)
for payload in [b'ABCD', b'a'*256, bytes(range(1,256))+bytes(range(255,-1,-1)),b'\xff\x00'*1000,bytes(random.randrange(256) for _ in range(4096))]:
 slots=['00']*12
 slots[10]=payload.hex()
 slots[11]=payload[::-1].hex()
 d='X'.join(slots)
 want=payload+d.encode()+payload[::-1]
 program=run('python',source.replace(D,d).encode())
 result=run('piet',program)
 if result!=want:raise ValueError((want[:15],result[:15]))
 print('PASS',sha(want),len(want),'bytes',len(program),'ppm',len(piet(want)),'prior encoding bytes')
