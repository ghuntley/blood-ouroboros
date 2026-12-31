import collections,string
D='__INSERT_TABLE__'
A='0123456789abcdefX'
class Source(str):pass
def init(i):
 commands=[]
 for k in reversed(range(8)):
  if i>>k&1:
   commands.append('[%d] %s %s;'%(i,'<' if commands else '<<','-'*(k+1)))
 return ''.join(commands)
def code(t):return ''.join('[%d] >;'%v for v in t.encode())
def dyn(d,k):return d.translate({ord(c):code(c) for c in set(d)})
def enc(s):
 assert '\0' not in s
 first=''.join(init(b) for b in sorted(set((s.replace(D,'')+A).encode())))
 x=Source(first+D.join(dyn(t,None) for t in s.split(D))+'\n')
 x.raw=s;x.first=first
 return x
def calyre(x):
 if not isinstance(x,Source):
  import goteamfj
  return goteamfj.calyre(x)
 s=x.raw
 pool=[c for c in string.ascii_letters if c not in A]
 e=pool.pop()
 keys=pool+[e+c for c in pool]+[e*2+c for c in pool]+[e*3+c for c in pool]
 hist=collections.Counter(s.replace(D,'')+A)
 mapping=dict(zip([c for c,n in hist.most_common()],keys))
 assert len(mapping)==len(hist)
 body=D.join(t.translate(str.maketrans(mapping)) for t in s.split(D))
 pairs=[(c,mapping[c]) for c in A]+[(mapping[c],code(c)) for c in reversed(mapping)]
 return 'print("'+x.first+'" + "'+body+'"'+''.join('.replace("'+k+'", "'+v+'")' for k,v in pairs)+')\n'
wrap={'punct19':enc}
overrides={'calyre':calyre}
labels={'punct19':['Punctuation','Byte assignments, powers of two, addition, copying and output / CPython WASI']}
reject={'punct19':'[2] >;'}
def register(reg):
 reg('punct19','python',['-B','/tools/sun56019c/main.py'],[('[0] << -------; [0] < ----; [0] >;','H'),('[4] << ------; [3] << [4]; [3] < -; [3] >;[4] >;','! '),('[0] << -------;[0] < --;[0] >;[0] < -;[0] >;','BC')],'esolangs.org/w/index.php?title=Punctuation&oldid=148034')
