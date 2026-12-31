# SPDX-License-Identifier: MIT
import collections,json
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
def delta(n):
 t=(n+5)//10; r=n-10*t
 return '('*t+')'*(-t)+'+'*r+'-'*(-r)
def put(n):
 return ':'+min((delta(n),'(*'+delta(n-100)),key=len)+';'
rules={n:put(n) for n in range(128)}
def dyn(d,k):
 assert d.isascii()
 return d.translate(rules)
class Program(str):pass
def emit(s):
 v=Program(D.join(dyn(x,None) for x in s.split(D))+'.\n')
 v.raw=s;return v
def host(s):
 letters='ghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWYZ'
 pool=list(letters)+['_'+x+y for x in letters for y in letters]
 counts=collections.Counter(s.raw.replace(D,''))
 ids={c:c for c in alpha}
 for c,_ in counts.most_common():
  if c not in ids:ids[c]=pool.pop(0)
 text=D.join(x.translate(str.maketrans(ids)) for x in s.raw.split(D))
 pairs=[(ids[c],rules[ord(c)]) for c in sorted(ids,key=lambda c:(-len(ids[c]),counts[c]))]
 y=json.dumps(text)
 for a,b in pairs:y='replace('+y+',"'+a+'","'+b+'")'
 return 'say '+y+' + "."\n'
wrap={'atm12':emit}
bridges={'velto':host}
labels={'atm12':['AutomataFuck','One iteration of tape arithmetic and conditional skips / C WASI']}
def register(reg):
 reg('atm12','sky58012c',[],[(':++*_.','4'),(':(_>:+++_<--_.','1038'),(':^+_#++#+_.','01'),(emit('Hi!'),'Hi!')],'esolangs.org/w/index.php?oldid=88547')
