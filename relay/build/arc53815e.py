import teamrustctf as ctf
D='__INSERT_TABLE__'
def op(c):
 n=ord(c)
 if c.isdigit():n-=48
 return '+'*n+('#' if c.isdigit() else '.')+'-'*n
def code(s):
 return s.translate({i:op(chr(i)) for i in range(128)})
class Program(str):pass
def gch(s):
 assert s.isascii()
 v=Program('?'+D.join(code(q) for q in s.split(D))+'\n')
 v.target=s
 return v
def table(s):return code(ctf.encode(s))
def sed(s):
 x=s.target
 assert x.endswith('\n.$[2|2]\n')
 bits,tail=x.split('\n',1)
 # Store static nibbles as one symbol and expand each via its own rule.
 # Dynamic characters expand directly, avoiding global per-bit substitutions.
 import re
 def pack(t):
  assert len(t)%4==0
  return re.sub(r'....',lambda m:chr(65+int(m[0],2)),t)
 out='s@^@?'+D.join(map(pack,bits.split(D)))+code('\n'+tail)+'@'
 for i in range(16):
  out+=';s@'+chr(65+i)+'@'+code(format(i,'04b'))+'@g'
 for c in '0123456789abcdefX':
  out+=';s@'+c+'@'+table(c)+'@g'
 return out+'\n'
wrap={'gch15':gch}
prior={'sed':sed}
labels={'gch15':['Goto Considered Harmless','Position arithmetic, relative jumps and ASCII output / C WASI']}
def register(reg):
 reg('gch15','arc53815e',[],[('????++#','8'),('??++<-#','3'),('?+++?++#','3'),('?+#-##','100')],'esolangs.org/w/index.php?title=Goto_Considered_Harmless&oldid=112539')
