"""Compare against a separate copy with the original chef-lang interpreter."""
from test import R, command, sp,sha
from pylangs import chef
from pathlib import Path
import sys,itertools,time
baseline=Path(sys.argv[1]).resolve()
if baseline==R:raise ValueError("separate interpreter required")
def compare(i,src):
 results=[]
 for root in (baseline,R):
  args=[arg.replace(str(R),str(root)) for arg in command('chef')]
  t=time.monotonic()
  p=sp.run(args,input=src,capture_output=True,timeout=600,cwd=root)
  if p.returncode:raise ValueError((i,p.stderr[-255:]))
  results.append((p.stdout,time.monotonic()-t))
 if results[0][0]!=results[1][0]:raise ValueError(i)
 print('PASS',i,len(src),len(results[0][0]),sha(results[0][0]),*(round(r[1],3) for r in results),flush=True)
for i,words in enumerate(itertools.product(['water','juice','milk'],repeat=3)):
 compare(i,chef('65 ml water\n66 ml juice\n67 ml milk','\n'.join('Put '+s+' into mixing bowl.' for s in words)).encode())
compare('duplicate',chef('65 ml milk\n66 ml milk','Put milk into mixing bowl.').encode())
compare('update',chef('65 ml water\n66 ml milk','Put milk into mixing bowl.\nFold water into mixing bowl.\nPut water into mixing bowl.').encode())
if sys.argv[2:]:compare('relay',Path(sys.argv[2]).read_bytes())
