from collections import deque,Counter
from functools import lru_cache
import sun56026a
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
@lru_cache(None)
def route(start):
 # Short arithmetic expressions using increments, decrements, resets and squares.
 q=deque([start]);seen={start:''}
 while q:
  n=q.popleft()
  for k,z in (('+',n+1),('-',n-1),('^',n*n),('&',0)):
   if 0<=z<=1050 and z not in seen:
    seen[z]=seen[n]+k;q.append(z)
 return seen
def operands(i):
 if i<=8:return (i+1000,1000,2,5)
 if i==44:return (444,5)
 return (i,5)
@lru_cache(None)
def word(k,i):
 nums=operands(i)
 if k=='fourq26':return ''.join(str(v)+'\n' for v in nums)
 prev=5;s=''
 for v in nums:
  s+=route(prev)[v]+'=';prev=v
 return s
def table(d,k):
 return d.translate({ord(c):word(k,ord(c)) for c in set(d)})
class Source(str):pass
def make(raw,k):
 assert raw.isascii()
 t=D.join(table(part,k) for part in raw.split(D))
 src=Source('+++++'+t+'&=\n' if k=='math18' else t+'0\n')
 src.raw=raw
 return src
def kova(s):
 # Reuse the existing Kova string rewriting compiler with arithmetic paths.
 t=Source(s);t.raw=s.raw
 t.codes={c:word('math18',ord(c)) for c in set(t.raw.replace(D,'')+alpha)}
 src=sun56026a.host(t,'kova')
 assert src.startswith('print(') and src.endswith("+'0')\n")
 return "print('+++++'+"+src[6:-6]+"+'&=')\n"
wrap={'math18':lambda s:make(s.raw,'math18')}
prior={'kova':kova,'fourq26':lambda s:make(s,'fourq26')}
labels={'math18':['Symbolmathing','Integer accumulator, square, reset and numeric output / C17 WASI']}
controls={'math18':[('+++=-=-=-','3\n2\n1\n'),('++++^=','16\n'),('--^=++&-=','4\n-1\n')],'fourq26':[('65\n5\n444\n5\n0\n','A,')]}
bad={'math18':'+++%','fourq26':'4'}
def register(reg):
 reg('math18','sky58018b',[],controls['math18'],'esolangs.org/w/index.php?title=Symbolmathing&oldid=161009')
 def queue(k,vm,args,cases,ref):
  if k=='fourq26':reg(k,vm,['-B','/tools/sky58018b/queue.py',k],cases+controls[k],ref)
 sun56026a.register(queue)
