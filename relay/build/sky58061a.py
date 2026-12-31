from urllib.parse import quote
D='__INSERT_TABLE__'
info={'mog61':('Moggler',204335,'Counter, persistent oracle, loops and bit output')}
labels={k:[n,desc+' / C WASI'] for k,(n,_,desc) in info.items()}
tests={'mog61':[('+\n+\n[\n1\n-\n]\n','11'),('(\n1\n)\n0\n','0'),('+\n(\n1\n)\n(\n0\n)\n+\n(\n1\n)','11')]}
bad={'mog61':'[\n1'}
checks={}
def register(reg):
 for k,(n,v,_) in info.items():
  reg(k,'sky58061a',[k],tests[k],'esolangs.org/w/index.php?title='+quote(n.replace(' ','_'))+'&oldid='+str(v))
class Source(str):pass
def bits(s):return s.translate({i:f'{i:08b}' for i in range(128)})
def dyn(d,k):
 if k=='bij61':return bytes61(d)
 if k=='nors19':return bits(d)
 if k=='mog61':return bits(d).translate({48:'0\n',49:'1\n'})
 raise KeyError(k)
def normals(s):
 assert s.isascii()
 v=Source('1'+D.join(map(bits,s.split(D))))
 v.raw=s
 return v
def mog(s):
 v=Source(s.translate({48:'0\n',49:'1\n'}))
 v.raw=s.raw
 return v
chains={22:['swarna cl58024 mog61 nors19']}
wrap={'mog61':mog}
prior={'nors19':normals}
import arc53859a as asm
info['bij61']=('Byte-based Instruction Jumping',100682,'Printable programs with console writes, accumulator, moving matches, logic and shifts')
labels['bij61']=[info['bij61'][0],info['bij61'][2]+' / C WASI']
tests['bij61']=[('XAA ~','A'),('XBBXCC ~','BC'),('Xz123z ~','z'),(' A','')]
bad['bij61']='XA'
def bytes61(x):return x.translate({i:'X'+chr(i)*2 for i in range(128)})
def bij(s):
 assert s.isascii() and all(9<=ord(c)<127 for c in s)
 term=next(c for c in 'ZYWTUVRSJLPQ?!~%&()*+=:' if c not in s+'0123456789abcdefX')
 t=Source(D.join(bytes61(v) for v in s.split(D))+' '+term)
 t.raw=s;t.term=term
 return t
def atto(t):
 def put(c):return 'DATA ['+str(ord(c))+']\n'+asm.bus(11,3)
 s=asm.atto(t.raw)
 s=s.replace('DRAW:\nCTRL+7 0\n'+asm.bus(5,0),'DRAW:\nCTRL+7 0\n'+asm.bus(5,0)+put('X')+'DATA 1(32)\n')
 s=s.replace(asm.bus(11,3)+asm.bus(2,0),asm.bus(11,3)*2+asm.bus(2,0))
 return s.replace('DONE:\nCTRL+7 0\nCTRL+7 |','DONE:\nCTRL+7 0\n'+asm.bus(5,0)+put(' ')+put(t.term)+'CTRL+7 |')
wrap['bij61']=bij;prior['atto59']=atto
chains[18]=['atto59 bij61 xah59']
