from teamrustp import Generated,encoders,D
from functools import lru_cache
from json import dumps as q
base='Y=0 0.Z=0.'
tail='break.'
@lru_cache(None)
def emit(c):return ''.join('io<Y.' if ord(c)>>j&1 else 'io<Z.' for j in range(8))
def cue(item):
 a,b=item.target.split(D)
 def replace(s,c,value):
  return 'strings.Replace('+s+','+q(c)+','+q(value)+',-1)'
 def code(s):
  # Keep source symbols distinct from every character emitted by Neck Sheen.
  # Expand the most frequent character last to limit CUE's intermediate values.
  reserved='io<YZ.'
  free=iter(c for c in '!?FGJKQW/|' if c not in s)
  marker=next(free)
  remap={c:next(free) for c in reserved if c in s}
  s=s.translate(str.maketrans(remap))
  s=s.replace('\\'*511,marker)
  assert '"#####' not in s and '\\#####' not in s and '\n' not in s
  x='#####"'+s+'"#####'
  for c in sorted(set(s)-set(remap.values())-{marker,'\\'}):
   x=replace(x,c,emit(c))
  for c,alias in remap.items():x=replace(x,alias,emit(c))
  x=replace(x,'\\',emit('\\'))
  if marker in s:
   x='strings.Replace('+x+','+q(marker)+',strings.Repeat('+q(emit('\\'))+',511),-1)'
  return x
 d=q(D)
 for c in '0123456789abcdefX':d=replace(d,c,emit(c))
 return 'import "strings"\n"'+base+'"+'+code(a)+'+'+d+'+'+code(b)+'+"'+tail+'"'
wrap={'necksheen':lambda s:Generated(s,emit,base,tail),'cue':cue}
encoders['necksheen']=emit
labels={'necksheen':['Neck Sheen','qpliu Go']}
def register(reg):
 reg('necksheen','teamrustbc',['neck'],[(base+emit('A')+tail,'A'),('io<0 0.'*7+'io<0.'+tail,chr(127))],'github.com/qpliu/esolang/tree/master/necksheen')
