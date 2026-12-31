# SPDX-License-Identifier: MIT
from collections import Counter
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
def star(n):return '['+'v'.join('!' if b=='0' else '' for b in format(n,'08b'))+'];v'
def dyn(d,k):return d.translate({i:star(i) for i in range(256)})
class Program(str):pass
def emit(s):
 raw=s.encode().decode('latin1')
 v=Program(D.join(dyn(t,None) for t in raw.split(D))+'\n')
 v.raw=raw
 return v
def pip(s):
 keys='ghijklmnopqrstuwxyzABCDEFGHIJKLMNOPQRSTUVWYZ'
 pool=list(keys)+['_'+x+y for x in keys for y in keys]
 index={c:c for c in alpha}
 for c,_ in Counter(s.raw).most_common():
  if c not in index:index[c]=pool.pop(0)
 text=D.join(x.translate(str.maketrans(index)) for x in s.raw.split(D))
 rules=[(v,star(ord(c))) for c,v in sorted(index.items(),key=lambda p:-len(p[1]))]
 return '"'+text+'"R['+''.join('"'+a+'"' for a,b in rules)+']['+''.join('"'+b+'"' for a,b in rules)+']\n'
wrap={'bangstar12':emit}
bridges={'pip':pip}
labels={'bangstar12':['!@a*','Binary star selections and conditional movement / C WASI']}
def register(reg):
 reg('bangstar12','sun56012b',[],[('[!vv!v!v!v!v!v];','A'),('[!+vvvvvv];','?'),('!v!vvvvvv^^^^^^^[vvvvvvv];','?'),(emit('Hi!'),'Hi!')],'esolangs.org/w/index.php?oldid=151880')
