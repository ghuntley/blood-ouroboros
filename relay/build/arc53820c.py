import arc53820b as bits
from collections import Counter
import string
D=bits.D
A=bits.cont.alpha
def key(c):return 2+A.index(c)*32
def store(i,t):return ''.join(f'A {i+j} {ord(c)}\n' for j,c in enumerate(t))
def output(i,t):return f'O {i} {len(t)}\n'
def dyn(c):return output(key(c),bits.expand(c,None))
def expand(d,k):return d.translate({ord(c):dyn(c) for c in A})
class Code(str):pass
def emit(s):
 x=s.plain
 header=''.join(store(key(c),bits.expand(c,None)) for c in A)
 chars=[c for c,n in Counter(x.replace(D,'')).most_common()]
 lookup={}
 for j,c in enumerate(chars):
    addr=600+j*16
    code=bits.bits(ord(c))
    header+=store(addr,code)
    lookup[c]=output(addr,code)
 z=Code(header+D.join(t.translate({ord(c):lookup[c] for c in chars}) for t in x.split(D)))
 z.setup=header,chars,x,lookup
 return z
wrap={'addfuck20':emit}
labels={'addfuck20':['Addfuck','Signed 32-bit direct, indirect and carry additions / C WASI']}
bad={'addfuck20':'A 2 1\nIA 3 65536'}
def register(reg):
 reg('addfuck20','arc53820c',[],[('A 2 60\nA 2 5\nO 2 1','A'),('A 2 66\nA 3 2\nIA 5 3\nO 5 1','B'),('A 3 67\nA 4 2147483647\nA 4 1\nCA 2 3\nO 2 1','C')],'esolangs.org/w/index.php?title=Addfuck&oldid=197845')
