import orbit46b as old
D='__INSERT_TABLE__'
A='0123456789abcdefX'
def code(n):
 if n<5:return '0'+'.'*n
 opts=[codebook[n-1]+'.']
 for i in range(2,n):
  if i*i==n:opts.append(codebook[i]+':*')
  if n%i==0:opts.append(codebook[i]+codebook[n//i]+'*')
  if 2*i==n:opts.append(codebook[i]+':+')
 return min(opts,key=len)
codebook=[]
for i in range(128):codebook.append(code(i))
lut={i:c+'P' for i,c in enumerate(codebook)}
def encode(s):return s.translate(lut)
def table(d):return encode(d)
class Stackie(str):pass
def wrapit(s):
 assert s.isascii()
 t=Stackie(']'+D.join(map(encode,s.split(D)))+'@X')
 t.raw=s
 return t
def parent(s):
 a,b=s.raw.split(D)
 def quote(t):return old.encode(t)[13:-3]
 def expr(t):
  special='0P:+*.~'
  keys={c:'~'+k for c,k in zip(special,'abcdefg')}
  body=''.join(keys.get(c,c) for c in t)
  codes=[(keys[c],encode(c)) for c in special]+[(c,encode(c)) for c in sorted(set(t)-set(special))]
  return quote(body)+''.join('.replace('+quote(c)+','+quote(v)+')' for c,v in codes)
 mid=quote(D)+''.join('.replace('+quote(c)+','+quote(encode(c))+')' for c in A)
 return "System.debug(']'+ "+expr(a)+" + "+mid+" + "+expr(b)+" + '@X');\n"
wrap={'stkie43':wrapit}
labels={'stkie43':['STACKIE','Two-dimensional directional stack machine and output buffer / C WASI']}
tests={'stkie43':[(']0...:*p@X','9'),(']0...v\n     p\n     @\n     X','3'),(']0.!p0.!p@0pX','00'),(']0#..0.+p@X','2')]}
bad={'stkie43':']0...p@'}
refs={'stkie43':'esolangs.org/w/index.php?title=STACKIE&oldid=105208'}
def register(reg):reg('stkie43','sun56043b',['stkie43'],tests['stkie43'],refs['stkie43'])
