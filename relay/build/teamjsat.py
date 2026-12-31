import re,json
D='__INSERT_TABLE__'
head='B()A((()))C(())'
from functools import lru_cache
codes={'0':'ABC','1':'ABB'}
def encode(bits):
 out=['']
 for end in range(1,len(bits)+1):
  out.append(min((out[end-len(k)]+v for k,v in codes.items() if bits[:end].endswith(k)),key=len))
 return out[-1]
for i,alias in enumerate('DFGHJKMOPQUVWY'):
 bits=bin(i+2)[3:]
 head+=('C' if i%2==0 else '')+alias+'('+encode(bits)+')'
 codes[bits*2]=alias
@lru_cache(maxsize=128)
def emit(c):return encode(f'{ord(c):08b}'[::-1])
class Program(str):pass
def topm(s):
 assert s.isascii()
 x=Program(head+D.join(''.join(map(emit,v)) for v in s.split(D)))
 x.target=s
 return x
def q(s):return json.dumps(s).replace('{','{{').replace('}','}}')
def rill(item):
 s=item.target
 chars=set(s.replace(D,'')+'0123456789Xabcdef')
 letters=set(''.join(codes.values()))
 free=iter(c for c in 'Zz@%#~!/&' if c not in chars|letters)
 lookup={c:next(free) for c in sorted(letters&chars)}
 t=next(free)
 x=q(t+s)
 for c in sorted(chars):
  bits=emit(c).translate(str.maketrans(lookup))
  x+=' -> .replace_all('+q(re.escape(c) if c in r'\.^$()[]{}?*+|' else c)+','+q(bits)+')'
 for c,v in [(m,k) for k,m in lookup.items()]+[(t,head)]:x+=' -> .replace_all('+q(c)+','+q(v)+')'
 return x+'\n'
wrap={'topm':topm,'rill':rill}
rows=[('topm','Transortogonal Polymorphism','Hakerh400 / QuickJS','esolangs.org/wiki/Transortogonal_Polymorphism',('B()A((()))C(())ABBABCABB','\x05'),('B()A((()))C(())(ABB)','\x03'),'A(A)')]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsat-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
