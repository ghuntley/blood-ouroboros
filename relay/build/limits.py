"""Independent size probes for wrapped programs. Test stdout byte for byte."""
from blocks import *
from test import *
from concurrent.futures import ThreadPoolExecutor
def targets():
 for _,group in order(True):
  *wrappers,anchor=group.split()
  src=(R/'build/anchors'/(anchor+'.in')).read_text()
  for n in wrappers[::-1]:
   new=wrap[n](src)
   if not sys.argv[2:] or n in sys.argv[2:]:yield (n,new,src)
   src=new
def probe(entry):
 n,src,dest=entry
 d=(('0123456789abcdef'*256+'X')*(size//4097+1))[:size]
 before=src.replace(D,java_table(d,n))
 if n=="uiua":before=rustlangs.uiua_lines(before)
 before=before.encode()
 names=next(g.split() for _,g in order(True) if n in g.split())
 expected=dest.replace(D,java_table(d,names[names.index(n)+1]) if n in names else d)
 if n=="rune":expected=rustlangs.uiua_lines(expected)
 expected=expected.encode()
 try:
  out=run(n,before)
  if out!=expected:raise ValueError('mismatch at '+str(next((i for i,(a,b) in enumerate(zip(expected,out)) if a!=b),min(len(out),len(expected)))))
  print(n,size,len(before),'PASS',len(out),sha(out),flush=True)
 except Exception as exc:print(n,size,len(before),'FAIL',type(exc).__name__,flush=True)
size=int(sys.argv[1])
with ThreadPoolExecutor(max_workers=12 if size<=65536 else 4) as pool:list(pool.map(probe,targets()))
