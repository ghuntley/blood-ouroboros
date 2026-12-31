"""Compare C/WASI and Ruby on byte output, branching, loops, addressing and EOF."""
from test import run,R,sha,command
from native import native
from slotcodec import decode
from blocks import construct,D
import subprocess
programs=['6 #OUT 3 0 0 -1 65','9 10 3 10 -1 6 0 0 -1 1 67',
          '9 10 6 11 -1 6 0 0 -1 3 2 65','9 10 6 11 -1 6 0 0 -1 3 4 65',
          '12 -1 3 13 14 9 15 15 0 0 0 -1 90 1 4 0',
          '#IN 9 3 9 #OUT 6 0 0 -1 66','-2 -1 3 0 0 -1 67 0']
for value in [0,1,9,10,32,65,127,128,200,255,-1,256,513]:
    programs.append('6 -1 3 0 0 -1 '+str(value))
for i,s in enumerate(programs):
    data=s.encode()
    x=run('subleq',data)
    if x!=native('subleq',data):raise ValueError((i,x))
    print('PASS example',i,x.hex(),flush=True)
for data in [b'1 2',b'0 99 1',b'#BAD 1 2',b'3 4 -1 1 -9223372036854775808',b'9999999999999999999999 1 0']:
    p=subprocess.run(command('subleq'),input=data,capture_output=True,timeout=5)
    if not p.returncode or p.stdout or not p.stderr:raise ValueError(data)
    print('REJECT',data,flush=True)
for full in (False,True):
    d=construct(full)[1].decode().split('r#"')[1].split('"#')[0]
    parts=d.split('X')
    code=(R/'build/anchors/php.in').read_text().replace(D,d).encode()
    data=run('php',code)
    expected=decode(4,parts[8])+d.encode()+decode(4,parts[9])
    if run('subleq',data)!=expected or native('subleq',data)!=expected:raise ValueError(full)
    print('PASS relay',full,len(data),sha(expected),flush=True)
