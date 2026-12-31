"""Compare unmodified macOS upstream interpreters with Wasmer on the same source bytes.
Pass the directory containing the three native executables as the only argument.
"""
import sys,tempfile,subprocess,hashlib
from pathlib import Path
from blocks import construct,order,D,wrap
from test import run,G,R
native=Path(sys.argv[1]).resolve()
names,seed=construct(True)
table=seed.decode().split('r#"')[1].split('"#')[0]
*w,anchor=next(g for _,g in order(True) if 'dstack' in g.split()).split()
s=(R/'build/anchors'/(anchor+'.in')).read_text()
with tempfile.TemporaryDirectory() as td:
 for k in reversed(w):
  u=wrap[k](s)
  if k in ['dstack','roop','fission']:
   pad=('0123456789abcdefX'*62000)[:1048576]
   cases=list(G[k]['tests'])+[(u.replace(D,v),s.replace(D,v)) for v in (table,pad)]
   for i,(src,expected) in enumerate(cases):
    src=src.encode()
    file=Path(td)/'program'
    file.write_bytes(src)
    real=subprocess.run([str(native/k),str(file)],cwd=td,capture_output=True,timeout=60,check=True).stdout
    guest=run(k,src)
    assert real==guest==expected.encode(),(k,i,len(real),len(guest))
    print('PASS',k,i,len(src),len(real),hashlib.sha256(real).hexdigest(),flush=True)
  s=u
