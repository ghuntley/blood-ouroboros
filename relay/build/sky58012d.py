# SPDX-License-Identifier: MIT
import collections,json
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
def row(n,a='⎢',b='⎥'):return a+f'[{n}]'.ljust(5)+b+'\n'
rules={n:row(n) for n in range(128)}
def dyn(d,k):
 assert d.isascii()
 return d.translate(rules)
class Program(str):pass
def emit(s):
 pre=row(ord(s[0]),'⎡','⎤')
 end=row(ord(s[-1]),'⎣','⎦')
 v=Program(pre+D.join(dyn(x,None) for x in s[1:-1].split(D))+end)
 v.raw=s[1:-1];v.pre=pre;v.end=end[:-1];return v
def quote(x):return json.dumps(x,ensure_ascii=False)
def host(s):
 letters='ghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWYZ'
 pool=list(letters)+['_'+x+y for x in letters for y in letters]
 counts=collections.Counter(s.raw.replace(D,''))
 ids={}
 for c in sorted(set(alpha)|set(counts),key=lambda c:(-counts[c],c)):ids[c]=pool.pop(0)
 text=D.join(x.translate(str.maketrans(ids)) for x in s.raw.split(D))
 pairs=[(c,ids[c]) for c in alpha]
 pairs.extend((ids[c],rules[ord(c)]) for c in sorted(ids,key=lambda c:(-len(ids[c]),counts[c])))
 code='start {\nmut t = '+quote(text)+'\n'
 for a,b in pairs:code+='t = replace(t,'+quote(a)+','+quote(b)+')\n'
 return code+'print('+quote(s.pre)+' + t + '+quote(s.end)+')\n}\n'
wrap={'hydrogen12':emit}
bridges={'aryanblock':host}
labels={'hydrogen12':['Hydrogen','Vertical ASCII sets and equality branches / C WASI']}
def branch(a,b):return f'[{a}][{b}]⎡⎡[65]⎤      ⎤\n      ⎣⎢    ⎥⎡[66]⎤⎦\n       ⎣    ⎦⎢    ⎥\n             ⎣    ⎦\n'
def register(reg):
 reg('hydrogen12','sky58012d',[],[(branch(2,2),'A'),(branch(1,2),'B'),('⎡[84]⎤\n⎢[49]⎥\n⎣[33]⎦','T1!'),(emit('Hi!'),'Hi!')],'esolangs.org/w/index.php?oldid=155672')
