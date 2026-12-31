"""Compare actual generated stage inputs with native tools before long replays."""
from blocks import *
from test import *
from concurrent.futures import ThreadPoolExecutor
from native import native
def check(entry):
 n,src=entry
 data=src.encode()
 a=run(n,data)
 b=native(n,data)
 if a!=b:raise ValueError((n,len(a),len(b),a[:35],b[:35]))
 print('PASS',n,len(a),sha(a),flush=True)
def cases():
 _,initial=construct(True)
 d=initial.decode().split('r#"')[1].split('"#')[0]
 for _,group in order(True):
  *wrappers,anchor=group.split()
  src=(R/'build/anchors'/(anchor+'.in')).read_text()
  for k in [anchor]+wrappers[::-1]:
   if k!=anchor:src=wrap[k](src)
   if k in sys.argv[1:]:yield (k,src.replace(D,d))
with ThreadPoolExecutor(max_workers=12) as pool:list(pool.map(check,cases()))
