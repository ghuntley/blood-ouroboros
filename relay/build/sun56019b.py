import collections,string,json
D='__INSERT_TABLE__'
A='0123456789abcdefX'
class Src(str):pass
def byte(i):return format(i,'08b').translate(str.maketrans({'1':'00','0':'10'}))
def dyn(d,k):return d.translate({ord(c):byte(ord(c)) for c in set(d)})
def enc(s):
 assert s.isascii()
 x=Src('00'+D.join(dyn(a,None) for a in s.split(D))+'\n')
 x.raw=s
 return x
def pack(s,code):
 pool=[c for c in string.ascii_letters if c not in A]
 e=pool.pop()
 keys=pool+[e+c for c in pool]+[e*2+c for c in pool]+[e*3+c for c in pool]+[e*4+c for c in pool]
 runs={chr(0x100+i):'\\'*n for i,n in enumerate([64,8]) if '\\'*n in s}
 for c,r in runs.items():s=s.replace(r,c)
 hist=collections.Counter(s.replace(D,'')+A)
 mapping=dict(zip([c for c,n in hist.most_common()],keys))
 assert len(mapping)==len(hist)
 body=D.join(t.translate(str.maketrans(mapping)) for t in s.split(D))
 pairs=[(c,mapping[c]) for c in A]+[(mapping[c],code(runs.get(c,c))) for c in reversed(mapping)]
 return body,pairs
def swarna(x):
 if not isinstance(x,Src):
  import goteamfl
  return goteamfl.swarna(x)
 body,ops=pack(x.raw,lambda t:dyn(t,None))
 return 'let src = "'+body+'"; '+''.join('src = replace(src,"'+k+'","'+v+'"); ' for k,v in ops)+'print("00" + src)\n'
wrap={'nors19':enc}
overrides={'swarna':swarna}
labels={'nors19':['Nors','Pairwise NOR state transition and byte-aligned output / CPython WASI']}
reject={'nors19':'10010210'}
def register(reg):
 reg('nors19','python',['-B','/tools/sun56019b/main.py'],[('1 01001000 01101001','Hi'),('001000101010101000','A'),('00'+'11'*8,'\0'),('1 00100001','!')],'esolangs.org/w/index.php?title=Nors&oldid=94328')
