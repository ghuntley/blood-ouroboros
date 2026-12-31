D='__INSERT_TABLE__'
ABC='0123456789abcdefX'
class Program(str):pass
def table(d,k):
 return encode(d) if k in wrap else d
def emit(s):
 out=Program(prefix+D.join(map(encode,s.split(D)))+suffix)
 out.raw=s
 return out
def compress(s,avoid,protected=False):
 import collections,string
 text=s.raw.replace(D,'')
 letters=sorted(set(text)|set(ABC),key=lambda c:(-text.count(c),c))
 keys=list('ghijklmnopqrsuvwxyz')
 keys+=['t'+a+b for a in keys for b in keys]
 def more(i):return '~'+'^'*(i+1)+'~'
 trans={c:c for c in ABC if c not in avoid}
 extras=[c for c in letters if c not in trans]
 for i,c in enumerate(extras):trans[c]=keys[i] if i<len(keys) else more(i-len(keys))
 raw=D.join(t.translate(str.maketrans(trans)) for t in s.raw.split(D))
 subs=[(c,trans[c]) for c in ABC if c in avoid]
 subs+=sorted([(key,encode(c)) for c,key in trans.items()],key=lambda z:-len(z[0]) if len(z[0])>1 else int(z[0] in ABC))
 return raw,subs
import math
prefix=','
suffix=''
def routines():
 paths=['','!']
 for n in range(2,256):
  options=[paths[n-1]+'"!>!+']
  if n%2==0:options.append(paths[n//2]+'"+')
  if math.isqrt(n)**2==n:options.append(paths[math.isqrt(n)]+'"*')
  paths.append(min(options,key=len))
 return [p+'~' for p in paths]
patterns=routines()
def encode(s):return ''.join(patterns[b] for b in s.encode())
def bridge(s):
 raw,rules=compress(s,'!>+*~"')
 rules.sort(key=lambda x:(-len(x[0]),raw.count(x[0]) if x[0] not in ABC else float('inf')))
 return '[]\n|",'+raw+'"|'+''.join('s/'+a+'/'+b+'/|' for a,b in rules)
wrap={'catrain06':emit}
labels={'catrain06':['Catgirl Rainfart','Alternating stack and queue execution over a shared deque / QuickJS']}
def register(reg):
 reg('catrain06','qjs',['--std','--script','/tools/arc53806f.js'],[
 ('11-\x60','0'),('1\x60','1'),('1!~','\x00'),('!"+"*~','\x04'),('11-~','\x01')
 ],'esolangs.org/wiki/Catgirl_Rainfart')
bad={'catrain06':['1[','!x','!{']}
