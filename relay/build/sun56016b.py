# SPDX-License-Identifier: 0BSD
from collections import Counter,deque
import string
D='__INSERT_TABLE__'
ABC='0123456789abcdefX'
class Source(str):pass
def shortest():
 def paths(back):
  graph={(0,0):''};q=deque(graph)
  t=-1 if back else 1
  while q:
   x,y=q.popleft();s=graph[x,y]
   for c,v,w in [('N',x+t,y),('S',x,y-t),('>',x+t*y,y),('<',x,y+t*x)]:
    z=(v%256,w%256)
    if z not in graph:graph[z]=c+s if back else s+c;q.append(z)
  return graph
 a,b=paths(False),paths(True)
 r={}
 for (x,y),pre in a.items():
  for c,v in [('O',x),('Q',y)]:
   s=pre+c+b[x,y]
   if v not in r or len(s)<len(r[v]):r[v]=s
 return r
lut={'dipole16':shortest()}
def enc(t,k):return t.encode().decode('latin1').translate(lut[k])
def emit(t,k):
 s=Source(D.join(enc(p,k) for p in t.split(D))+'\n')
 s.k=k;s.raw=t
 return s
def rules(s):
 blocked=ABC+'ZzJV'+''.join(lut[s.k].values())
 a=''.join(c for c in string.ascii_letters if c not in blocked)
 pool=iter(list(a)+[p+b for p in ['Z','z','ZZ','zz','Zz','zZ','zzz','ZZZ'] for b in a])
 f=Counter(s.raw.replace(D,'')+ABC)
 for c in ABC:f[c]+=600000
 keys={c:next(pool) for c,_ in f.most_common()}
 pairs=[(c,keys[c]) for c in ABC]
 body=D.join(x.translate(str.maketrans(keys)) for x in s.raw.split(D))
 pairs.extend((keys[c],enc(c,s.k)) for c in sorted(keys,key=lambda c:(-len(keys[c]),f[c])))
 return body,pairs

def gen(s):
 x,steps=rules(s)
 return 'plug in tea yeet t = ✨'+x+'✨ '+''.join('t = tea.swap_all(t,✨'+c+'✨,✨'+v+'✨) ' for c,v in steps)+'spill t\n'
wrap={k:lambda s,k=k:emit(s,k) for k in lut}
hosts={'genzplus':gen}
labels={'dipole16':['Dipole','Two modular cells with sum-guarded loops / C WASI']}
controls={'dipole16':[('NNNNN<><><>O','A'),('NNN!OS?','\x03'*3),('!N!Q??N<Q','\x01')]}
negative={'dipole16':'N!O'}
def register(reg):
 reg('dipole16','sun56016b',['dipole16'],controls['dipole16'],'esolangs.org/w/index.php?oldid=192886')
