from collections import Counter
from json import dumps as q
import string
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
class Program(str):pass
def atom(c):
 n=ord(c)
 assert 0<n<128
 return '+'+str(n)+'.+'+str(256-n)
def dyn(s,k):return s.translate({ord(c):atom(c) for c in set(s)})
def plus(s):
 t=Program(D.join(dyn(v,'pi5801') for v in s.split(D))+'\n');t.raw=s;return t
def pyth(t):
 def expr(s,rules):
  r=q(s)
  for a,b in rules:r=':'+r+q(a)+q(b)
  return r
 def section(s):
  tokens={c:k for (c,_),k in zip(Counter(s).most_common(),string.ascii_letters)}
  data=s.translate({ord(c):tokens.get(c,atom(c)) for c in set(s)})
  return expr(data,[(k,atom(c)) for c,k in tokens.items()])
 a,b=map(section,t.raw.split(D))
 tags=list(zip(alpha,'GHIJKLMNOPQRSTUVW'))
 d=expr(D,tags+[(k,atom(c)) for c,k in tags])
 return '++'+a+d+b
wrap={'pi5801':plus}
bridges={'pyth':pyth}
transforms=set(wrap)
labels={'pi5801':['PlusOrOutput','Byte accumulator, including the documented PlusIntOutput form / WASI C']}
bad={'pi5801':'-.'}
def register(reg):
 reg('pi5801','sky58001c',[],[('+++..','\x03\x03'),('+'*321+'.','A'),('+72.+33.','Hi'),('+287.+2.','\x1f!')],'esolangs.org/w/index.php?oldid=137546')
