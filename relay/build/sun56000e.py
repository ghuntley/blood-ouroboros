from collections import Counter
D='__INSERT_TABLE__'
abc='0123456789abcdefX'
class Program(str):pass
def table(s):return s.translate({ord(c):enc(c) for c in set(s)})
def emit(s):
 t=Program(prefix+D.join(map(table,s.split(D)))+suffix);t.raw=s
 return t
def parent(s):
 a,b=s.raw.split(D)
 quote=form[form.index('X')-1]
 def q(z):return quote+z.replace(chr(92),chr(92)*2).replace(quote,chr(92)+quote).replace('\n',r'\n')+quote
 def repl(k,v):return '.split('+q(k)+').join('+q(v)+')'
 chars=abc+''.join(c for c,_ in Counter(a+b).most_common() if c not in abc)
 reserved=set(''.join(enc(c) for c in chars))
 keys=[c for c in 'ghijklmnopqrstuvwxyzBCDEFGHIKLMNOPRSTUWY ,./;<>[]()=^|%&*' if c not in reserved]
 marks=iter(keys+['~'+k for k in keys]+[':'+k for k in keys]+['?'+k for k in keys])
 codes={k:k for k in abc if k not in reserved}
 codes.update({c:next(marks) for c in chars if c not in codes})
 def pack(v):return v.translate(str.maketrans(codes))
 d=q(D)+''.join(repl(k,codes[k]) for k in abc if codes[k]!=k)
 swaps=''.join(repl(codes[c],enc(c)) for c in reversed(chars))
 body='('+q(pack(a))+'+'+d+'+'+q(pack(b))+')'+swaps
 return form.replace(quote+'X'+quote,q(prefix)+'+'+body+'+'+q(suffix[:-1]))
prefix='>'
suffix='\n'
from functools import lru_cache
@lru_cache(None)
def value(n):
 if n==0:return 'O'
 if n==1:return 'OD#M'
 import math
 opts=[]
 for k in range(2,min(18,math.isqrt(n)+2)):
  v=(n+k-1)//k
  if v>=n:continue
  opts.append(('O'+'D'*k+'O'+'D'*v+'M'+'D'*(v*k-n)) if v<22 else value(k)+value(v)+'M'+'D'*(v*k-n))
  if v==k:opts.append(value(k)+'#M'+'D'*(v*k-n))
 k=math.isqrt(n-1)+1
 if k<n and k*k-n<32:opts.append(value(k)+'#M'+'D'*(k*k-n))
 return min(opts,key=len)
def enc(c):return value(ord(c))+'P'
cases=[('>ODDD#MN','9'),('>ODDODDDDDDDDN','-8'),('>ODDODDDDDDDDQN','4'),('>ODDDDDDDDD#MDDDDDDDDDDDDDDDDP','A'),(emit('abc\n'),'abc\n')]
bad=[b'>ODP',b'>OODQ']

form='print("X")\n'
wrap={'electra00':emit}
labels={'electra00':['Electra','Circuit path, stack and printers / C WASI']}
def register(reg):
 reg('electra00','sun56000e',[],cases,'esolangs.org/wiki/Electra')
