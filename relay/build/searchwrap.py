import sys
from concurrent.futures import ThreadPoolExecutor
from test import *
from blocks import *
def cases():
 for i,(_,group) in enumerate(order(True)):
  *w,a=group.split();s=Path('build/anchors/'+a+'.in').read_text()
  for n in [a]+w[::-1]:
   if n!=a:s=wrap[n](s)
   for k in sys.argv[1:]:
    if n!=k: yield k,n,s
def trial(t):
 k,n,s=t
 s=s.replace(D,"abc123Xfeed")
 try:
  program=wrap[k](s)
  if run(k,program.encode())==s.encode():print(k,n,len(program),flush=True)
 except Exception:pass
with ThreadPoolExecutor(12) as p:list(p.map(trial,cases()))
