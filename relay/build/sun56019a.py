import collections,string
D='__INSERT_TABLE__'
A='0123456789abcdefX'
class Source(str):pass
def code(c):return 'set,'+str(ord(c))+' chr '
def dyn(d,k):return d.translate({ord(c):code(c) for c in set(d)})
def fils(s):
 assert s.isascii() and '\r' not in s
 p=Source('{ main '+D.join(dyn(x,None) for x in s.split(D))+'hlt }\n')
 p.raw=s
 return p
def gojju(x):
 if not isinstance(x,Source):
  import teamrustoj
  return teamrustoj.gojju(x)
 s=x.raw
 pool=[c for c in string.ascii_letters if c not in A+'sethcrCDFGHJKMOPQUVWYZ@']
 e=pool.pop()
 freq=collections.Counter(s.replace(D,'')+A)
 keys=pool+[e+c for c in pool]+[e*2+c for c in pool]+[e*3+c for c in pool]
 mapping=dict(zip([c for c,n in freq.most_common()],keys))
 assert len(mapping)==len(freq)
 body=D.join(t.translate(str.maketrans(mapping)) for t in s.split(D))
 pairs=[(c,mapping[c]) for c in A]+[(mapping[c],code(c)) for c in reversed(mapping)]
 return 'mut src = "'+body+'" '+''.join('src = replace(src,"'+a+'","'+b+'") ' for a,b in pairs)+'puts("{ main " + src + "hlt }")\n'
wrap={'filska19':fils}
overrides={'gojju':gojju}
labels={'filska19':['Filska','Subprogram memory, arithmetic, registers and transfers / CPython WASI']}
reject={'filska19':'{ main jmp,gone }'}
def register(reg):
 reg('filska19','python',['-B','/tools/sun56019a/main.py'],[('{ main set,7 tmx set,6 mul,m=mx prt hlt }','42'),('{ main set,65 chr inc chr hlt }','AB'),('{ main set,4 jmp,sub prt hlt } { sub set,9 prt jmp,main }','94'),('{ main set,3.5 prt hlt }','3.5')],'github.com/rkneusel9/StrangeCodeBook/blob/1c46565e7e98cfe0f25e1c762259f9083a54c448/chapter_12/filska.py')
