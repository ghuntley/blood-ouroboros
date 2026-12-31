# SPDX-License-Identifier: MIT
import collections,json
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
rules={n:f'{n:07b}'.translate(str.maketrans('01','rb')) for n in range(128)}
def dyn(d,k):
 assert d.isascii()
 return d.translate(rules)
class Program(str):pass
def emit(s):
 v=Program('@'+D.join(dyn(x,None) for x in s.split(D))+'$\n')
 v.raw=s;return v
def host(s):
 letters='ghijklmnopqstuvwxyzABCDEFGHIJKLMNOPQRSTUVWYZ'
 pool=list(letters)+['_'+x+y for x in letters for y in letters]
 ids={c:c for c in alpha}
 for c,_ in collections.Counter(s.raw).most_common():
  if c not in ids:ids[c]=pool.pop(0)
 text=D.join(x.translate(str.maketrans(ids)) for x in s.raw.split(D))
 pairs=[(k,rules[ord(c)]) for c,k in sorted(ids.items(),key=lambda p:-len(p[1]))]
 pairs.sort(key=lambda p:p[0]!='b')
 return '打印("@"+'+json.dumps(text)+''.join('.替换("'+a+'","'+b+'")' for a,b in pairs)+'+"$")\n'
wrap={'manufactoria12':emit}
bridges={'zhongyu':host}
labels={'manufactoria12':['Manufactoria','2D robot, colored queue, branches and conveyors / C WASI']}
def register(reg):
 reg('manufactoria12','sky58012a',['manufactoria12'],[('@brgby!','5'),('@br>v\n   ;j','r'),('@y>v\n   b;','yb'),(emit('Hi!'),'Hi!')],'esolangs.org/w/index.php?oldid=49811')
