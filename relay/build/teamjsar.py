from json import dumps
from teamjst import verdict as base
D='__INSERT_TABLE__'
ALPHA='0123456789Xabcdef'
keys='CDFGHJKMOPQUVWYZ'
symbols=dict(zip(ALPHA,list(keys)+['CC']))
def names(c):
 if c in symbols:return (symbols[c],)
 return ('Q'+keys[ord(c)%16],'Q'+keys[ord(c)//16])
def emit(c):return ''.join(k+'(),' for k in names(c))
def defn(k,n,b):return 'set('+k+',fn()('+','.join(f'w({n>>i&1})' for i in range(b))+')),'
head='0,1,eq,set,var,fn,r,w,e,'+''.join(defn('Q'+k,n,4) for n,k in enumerate(keys))+''.join(defn(k,ord(c),8) for c,k in symbols.items())
class Program(str):pass
def functional(s):
 assert s.isascii()
 x=Program(head+D.join(''.join(map(emit,v)) for v in s.split(D))+'0\n')
 x.target=s
 return x
def lit(c):return dumps(c).replace('{','\\{').replace('}','\\}')
def verdict(item):
 chars=set(item.target.replace(D,'')+ALPHA)
 assert not chars.intersection(keys+'@')
 x=base(item.target+'\n')[6:-2]
 for c in sorted(chars):
  expansion=''.join(k+'@' for k in names(c))
  x='join(split('+x+','+lit(c)+'),"'+expansion+'")'
 return 'print("'+head+'"+join(split('+x+',"@"),"(),")+"0")\n'
wrap={'functional':functional,'verdict':verdict}
rows=[('functional','Functional()','Hakerh400 / QuickJS','esolangs.org/wiki/Functional%28%29',('0,1,eq,set,var,fn,r,w,e,w(eq(0,0)),w(eq(1,0))','\x01'),('0,1,eq,set,var,fn,r,w,e,set(a,fn()(w(1),w(0))),a(),a()','\x05'),None)]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsar-'+n+'.js'],[a,b],url)
