# SPDX-License-Identifier: 0BSD
from collections import Counter
import string,json
D='__INSERT_TABLE__'
ABC='0123456789abcdefX'
class Source(str):pass
def offs(i,p,n):return p*max(i,0)+n*max(-i,0)
def binary(n):return format(n,'b')
def stack():
 # Sequence of negative constants. 'push k; subtract' is its own inverse.
 keys=[-88,-54,-48,-51,-97,-100,-57]
 def build(n):
  if n<4:return [n]
  x=build(n//3)+[3,14]
  return x+([n%3,12] if n%3 else [])
 def pack(seq):return ''.join(format(a,'04b') for a in seq)
 left=pack(sum([build(-n)+[0,13] for n in reversed(keys)],[])+[6]*3)
 def code(n):
  opt=[build(n)+[10,5]]
  for idx,v in enumerate(keys):
   j=idx-3
   if 0<=n+v<4:
    opt.append([6]*j+[7]*(-j)+[n+v,13,10,n+v,13]+[7]*j+[6]*(-j))
  return pack(min(opt,key=len))
 return left,code,''
def bundle():
 slots={-1:88,0:52,1:99}
 left='!'*50+':'*37+'!'+'!' +':'*46+'#'
 def code(n):
  return min((offs(j,'!','#')+"<'"+offs(n-x,':',';')+'&'+offs(-j,'!','#') for j,x in slots.items()),key=len)
 return left,code,''
def rootcmd(s):
 def chunk(v):
  m=int(''.join(str((int(c)+i)%10) for i,c in enumerate(v)))
  return str(m*m)+'\n'
 return ''.join(chunk(s[i:i+9]) for i in range(0,len(s),9))
def sqrtprogram():
 # All digits are pre-shifted, then squared in exact decimal blocks.
 order=[ord(c) for c in ABC+'xZyABCDEFGHIJKLMNOPQRSTUVWYhijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_ .()\n;,+-:"=']
 order+=list(range(256))
 order=list(dict.fromkeys(order))
 slots={x:(j+1)//2*(-1 if j%2 else 1) for j,x in enumerate(order)}
 values=sorted(slots,key=slots.get);center=-slots[values[0]]
 init='';prev=0
 for i,x in enumerate(values):
  # A cell to the right of an increment acquires parity equality.
  steps=(x-prev)%256
  init+='2'*steps+'1'
  if steps:
   prev=0
   for m in range(1,steps+1):prev=int((prev%2)==((x-steps+m)%2))
  else:prev=0
 init+='9'*(256-center)
 def code(n):return rootcmd(offs(slots[n],'1','9')+'4'+offs(-slots[n],'1','9'))
 return rootcmd(init),code,''
spec={'stackm16':stack(),'bundle16':bundle(),'sqr16':sqrtprogram(),'angl16':('!',lambda n:'x[+]%dP'%n,'!'),'logicg16':('',lambda n:'\n'.join(binary(n))+'\n---\n','')}
lut={k:{i:f(i) for i in range(256)} for k,(_,f,_) in spec.items()}
def enc(t,k):return t.encode().decode('latin1').translate(lut[k])
def emit(t,k):
 l,_,r=spec[k]
 v=Source(l+D.join(enc(a,k) for a in t.split(D))+r+('' if k in ('logicg16','sqr16') else '\n'));v.k=k;v.raw=t
 return v
def rules(v):
 k=v.k;left,_,right=spec[k]
 pool=''.join(c for c in string.ascii_letters if c not in ABC+'ZzJV'+''.join(lut[k].values()))
 tags=iter(list(pool)+[p+c for p in ['Z','z','ZZ','zz','Zz','zZ','ZZZ','zzz','ZZz','zzZ'] for c in pool])
 f=Counter(v.raw.replace(D,'')+ABC)
 for c in ABC:f[c]+=350000
 keys={c:next(tags) for c,_ in f.most_common()}
 parts=v.raw.split(D);assert len(parts)==2
 x=D.join(t.translate(str.maketrans(keys)) for t in parts)
 pairs=[(c,keys[c]) for c in ABC]
 pairs.extend((keys[c],enc(c,k)) for c in sorted(keys,key=lambda c:(-len(keys[c]),f[c])))
 if k in ('logicg16','sqr16'):
  assert parts[-1]
  # The predecessor emits the last newline itself.
  tag='Z'*6+next(tags)
  x=x[:-len(keys[parts[-1][-1]])]+tag
  pairs.insert(17,(tag,enc(parts[-1][-1],k)[:-1]))
 if left:
  tag='Z'*6+next(tags);x=tag+x;pairs.insert(17,(tag,left))
 if right:
  tag='Z'*6+next(tags);x+=tag;pairs.insert(17,(tag,right))
 return x,pairs
q=json.dumps
def bridge(s,h):
 x,pairs=rules(s)
 expr=q(x)
 if h=='vilm':
  for a,b in pairs:expr='str:replace_all '+expr+' '+q(a)+' '+q(b)
  return 'use data str:replace_all display '+expr+'\n'
 if h=='kenpali':
  return 'write('+expr+''.join(' | split(on: '+q(a)+') | join(on: '+q(b)+')' for a,b in pairs)+')\n'
 if h=='kidaieasy':
  for a,b in pairs:expr='replace '+q(a)+' with '+q(b)+' in '+expr
  return 'say '+expr+'\n'
 if h=='eslang':
  def quote(y):return "('"+r'\u0022'.replace('u005cu','u')+y+"' slice 1)"
  expr=quote(x)
  for a,b in pairs:expr='('+expr+' replace '+quote(a)+' '+quote(b)+')'
  return '(print '+expr+')\n'
 if h=='priyoscript':
  for a,b in pairs:expr='decorators.replaceAll('+expr+','+q(a)+','+q(b)+')'
  return 'monalisa {lisaaBring decorators\npriyoTell('+expr+')}\n'
 if h=='xae':
  for a,b in pairs:expr='join(split('+expr+','+q(a)+'),'+q(b)+')'
  return 'say '+expr+'\n'
names={'vilm':'stackm16','kenpali':'sqr16','eslang':'angl16','kidaieasy':'logicg16','priyoscript':'bundle16'}
hosts={h:lambda s,h=h:bridge(s,h) for h in names}
wrap={k:lambda s,k=k:emit(s,k) for k in spec}
info={
 'stackm16':('Stackmill',96988,'Bit-encoded rotating arithmetic stack',[
 ('0010 0011 1101 1010','\1'),('0010 0011 1110 1010','\6'),('0001 0010 0110 1010 0111 1010','\1\2'),('0001 1000 1010 0001 1101 1001','\1')],'0101'),
 'angl16':('ANGL',104056,'Selected-cell integer grid, locking and counted loops',[
 ('![+]65P!','A'),('!++@>+++mp!','6'),('![+>]3*pp!','11'),('!+.+++p!','1')],'!<!'),
 'logicg16':('LogicGate',160883,'Prefix Boolean gates, ASCII groups',[
 ('N0\n0\n0\n0\n0\n0\nA11','A'),('### skip\nO10\nN1\nA01','\4'),('A1N0\n---\nOO001\n0','\1\2')],'A0'),
 'bundle16':('Bundle Bungle',141873,'Multiple quasi-stacks with movable heads and paired duplication',[
 ('!!::&','\5'),("!:<'&;&",'\3\2'),('!!(;)!:&','\5'),('!#!&','\2')],'#'),
 'sqr16':('Sqrt(x)',190914,'Square-root decimal decoding and byte tape',[
 (rootcmd('224'),'\2'),(rootcmd('2814'),'\0'),(rootcmd('21294'),'\1'),(rootcmd('84'),'\1')],'3')}
labels={k:[n,d+' subset / C WASI'] for k,(n,_,d,_,_) in info.items()}
controls={k:v[3] for k,v in info.items()}
negative={k:v[4] for k,v in info.items()}
def register(reg):
 for k,(_,rev,_,examples,_) in info.items():reg(k,'sky58016a',[k],examples,'esolangs.org/w/index.php?oldid='+str(rev))
