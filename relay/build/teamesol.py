from functools import lru_cache
import teamjsaw,teamesob
D='__INSERT_TABLE__'
class Program(str):pass
head=''.join('>>'+','.join(f'{ord(c):08b}')+';' for c in 'CI')
def bits(s):return ''.join('>'+b+';' for b in s)
@lru_cache(maxsize=128)
def emit(c):return bits(teamjsaw.emit(c))
def enn(s):
 assert s.startswith('CI')
 x=Program(head+D.join(map(bits,s[2:].split(D))))
 x.follow=s
 return x
def obs(p):
 return teamesob.obs(p.follow).rstrip()+'.replace("0",">0;").replace("1",">1;").replace("CI","'+head+'")\n'
wrap={'enn':enn,'obs':obs}
labels={'enn':['Enn','WASI C port']}
def register(reg):
 reg('enn','teamesol',[],[('x=1,1;>x;x;>x;>','01\n'),('z=0,1;>z;>unknown;','10'),(head,'CI')],'github.com/las-r/enn/tree/be22cf4e395b7c82380231f3a7567ba649e6c1bc')
