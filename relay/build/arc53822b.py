import collections,itertools,string,nova21a
D='__INSERT_TABLE__'
A='0123456789abcdefX'
def paths():
 paths={0:''};q=collections.deque([0])
 while q:
  x=q.popleft()
  for op,y in [('i',x+1),('d',x-1),('s',x*x)]:
   if 0<=y<=255 and y not in paths:
    q.append(y);paths[y]=paths[x]+op
 return {chr(x):p+'.>' for x,p in paths.items()}
brain=paths()
def rot(s,order):
 p=0;z=[]
 for c in s:
  i=order.index(c)
  z.append('>'*((i-p)*3%5)+'.');p=(i+1)%5
 return ''.join(z)+'>'*(-p*3%5)
order=min(itertools.permutations('isd.>'),key=lambda a:sum(len(rot(brain[c],a)) for c in A))
init=''.join('+>>'*ord(c)+'>>>' for c in order)
rotor={k:rot(v,order) for k,v in brain.items()}
class Frame(str):pass
def encode(t,map):return t.translate({ord(c):v for c,v in map.items()})
def render(src,map):
 assert src.isascii()
 y=Frame(D.join(encode(x,map) for x in src.split(D)));y.o=src
 return y
def brainfish22(s):return render(s,brain)
def rotator22(s):
 z=Frame(init+render(s.o,rotor));z.o=s.o;return z
def power(s):
 if not hasattr(s,'o'):return nova21a.powerquerym(s)
 a,b=s.o.split(D)
 keys=string.ascii_letters+string.digits+"!$%&'*,-/:;=?@[]^_~"
 chars=A+''.join(c for c,n in collections.Counter(a+b).most_common() if c not in A)
 allowed=''.join(c for c in keys if c not in A)
 names=list(allowed[:-3])+[x+y for x in allowed[-3:] for y in allowed[:-3]]
 assert len(chars)-len(A)<=len(names)
 alias=dict(zip(chars,list(A)+names))
 val='"'+encode(a,alias)+D+encode(b,alias)+'"'
 pairs=','.join('{"'+alias[c]+'","'+rotor[c]+'"}' for c in reversed(chars))
 return '"'+init+'" & List.Accumulate({'+pairs+'},'+val+',(t,r)=>Text.Replace(t,r{0},r{1}))\n'
def table(d,k):return encode(d,rotor if k=='rotator22' else brain)
wrap={f.__name__:f for f in (rotator22,brainfish22)}
labels={'rotator22':['Rotator','Five rotating cells, jumps and ASCII output / WASI SDK 35'],'brainfish22':['Brainfish','Deadfish arithmetic, tape and loop interpreter / WASI SDK 35']}
tests={
'rotator22':[('+>>.','\x01'),('+++>>>>>>.','\x01'),('+>>+>>[>>.>>->>]>>','\x02\x01')],
'brainfish22':[('iiiiso','16'),('iii[>iid<d]>o','3'),('iiisis.','d')]}
bad={'rotator22':'[>>.','brainfish22':'i]'}
def register(reg):
 k='powerquerym'
 reg(k,'python',['-B','/tools/arc53822b/powerquerym.py'],nova21a.cases[k]+[('List.Accumulate({1..4},0,(total,n)=>total+n)','10'),('Text.Replace("aabc","a","X")','XXbc')],nova21a.refs[k])
 for k in wrap:reg(k,'arc53822b',[k],tests[k],'esolangs.org/wiki/'+labels[k][0])
