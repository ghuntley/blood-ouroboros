import string,math,collections
D='__INSERT_TABLE__'
ABC='0123456789abcdefX'
class Source(str):pass
def word(n):
 if n==0:raise ValueError('zero has no reciprocal')
 # Select a short signed decimal schedule from the interval rounding to n.
 def plan(t,q):
  if q==0:return '='*t
  step=10**q
  a,b=divmod(t,step)
  if b>step//2:a+=1;b-=step
  rest=plan(abs(b),q-1) if b else ''
  if b<0:rest=rest.translate(str.maketrans('=:',':='))
  return '='*a+('-'+rest if rest else '')
 def encode(v):
  f=plan(v,4)
  if v>50000:f='+'+plan(v,5)
  return f+'.'+f[::-1].translate(str.maketrans('=:+-',':=-+'))
 # q starts at -1, units are 1/100000.
 lo=200000//(2*n+1)+1
 hi=min(100000,200000//(2*n-1))
 candidates=[v for v in range(lo,hi+1) if v%10==0] or range(lo,hi+1)
 return min(map(encode,candidates),key=len)
ops=['']+[word(n) for n in range(1,256)]
def encode(s):return ''.join(ops[b] for b in s.encode())
def emit(s):
 x=Source('-'+D.join(encode(t) for t in s.split(D))+'\n')
 x.raw=s
 return x
def table(d,k):return encode(d) if k=='unitinterval06' else d
def bridge(s):
 pool=''.join(c for c in string.ascii_letters+string.digits+'%!&*+-.:;<=>?@^{}|~' if c not in ABC+'QZ~')
 count=collections.Counter(s.raw.replace(D,''))
 letters=list(ABC)+[c for c,n in count.most_common() if c not in ABC]
 assert len(letters)<=len(pool)+len(ABC)
 lookup=dict(zip(letters,ABC+pool))
 raw=D.join(t.translate(str.maketrans(lookup)) for t in s.raw.split(D))
 keys=','.join(lookup.values())
 vals=','.join(encode(c) for c in letters)
 return 'type old = ('+keys+')\ntype new = ('+vals+')\nembroider garment \''+raw+"'\nreplace garment -g old new\nembroider garment -p '-'\nsell\nembroider garment '\\n'\nhem garment\nsell\n"
wrap={'unitinterval06':emit}
labels={'unitinterval06':[')0,1(','[0,1] fixed precision fractional memory and overflow loops / QuickJS']}
def register(reg):
 reg('unitinterval06','qjs',['--std','--script','/tools/arc53806e.js'],[
 ('--=.','d'),('-=.','\n'),('--==.','2'),('=--=[==].','!')
 ],'esolangs.org/wiki/)0,1(')
bad={'unitinterval06':['.','[=','--]','-------=']}
