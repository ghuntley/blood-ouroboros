D='__INSERT_TABLE__'
labels={'gar03':['Gar','Counted signed stack literals and arithmetic / C WASI']}
def expr(x):
 opts=['>'*x+'\n']
 if x==0:return '>\n<\n+\n'
 for i in range(2,x):
  for j in {x//i,x//i+1}:
   if j<2:continue
   v='>'*i+'\n'+(':\n' if i==j else '>'*j+'\n')+'*\n'
   n=x-i*j
   opts.append(v+((('>' if n>0 else '<')*abs(n)+'\n+\n') if n else ''))
 return min(opts,key=len)
ops={i:expr(i) for i in range(128)}
def table(d,k):return d.translate(ops)
class Gar(str):pass
def encode(s):
 assert s.endswith('\n') and s.isascii()
 t=Gar(D.join(table(v,'') for v in s[:-1].split(D))+',,\n')
 t.raw=s[:-1];return t
wrap={'gar03':encode}
def parent(s):
 import string,collections
 raw=s.raw
 counts=collections.Counter(raw.replace(D,''))
 for c in 'abcdef0123456789X':counts[c]+=400000
 alphabet=string.ascii_letters+string.digits
 prefix='q'
 aliases={c:c for c in counts if c in alphabet and c!=prefix}
 for i,c in enumerate(sorted(set(counts)-set(aliases))):aliases[c]=prefix+str(i).zfill(2)
 src=D.join(v.translate({ord(c):x for c,x in aliases.items()}) for v in raw.split(D))
 text="'"+src+"'"
 for c in sorted(counts,key=lambda c:(len(aliases[c])==1,counts[c],c)):
  action="String.fromCharCode("+','.join(map(str,ops[ord(c)].encode()))+")"
  text+=".replaceAll('"+aliases[c]+"',"+action+")"
 return "print("+text+"+String.fromCharCode(44,44))\n"
hosts={'ritam':parent}
def register(reg):
 reg('gar03','sky58003a',[],[('>>>>>>>>\n:\n*\n>\n+\n,,','A\n'),('<<\n>>>\n-\n!','5\n'),('>>\n>>>>\n&\n-\n|\n!','2\n')],'esolangs.org/w/index.php?title=Gar&oldid=137409')
