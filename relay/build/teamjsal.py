import json
D='__INSERT_TABLE__'
def emit(c):return f'b{ord(c)} w '
head='main io = io out;out w r = '
stop='w f;t x y = x;f x y = y;'
def byte(i):return f'b{i} w = '+''.join('w t w '+('t' if i>>k&1 else 'f')+' ' for k in range(8))+';'
class Program(str):pass
def trivial(s):
 assert s.isascii()
 x=Program(head+D.join(''.join(map(emit,v)) for v in s.split(D))+stop+''.join(map(byte,range(128)))+'\n')
 x.target=s
 return x
def insitux(item):
 return '(print (str "'+head+'" (join "" (map #(str "b" (char-code %) " w ") '+json.dumps(item.target)+')) "'+stop+'" (join "" (map (fn x (str "b" x " w = " (join "" (map (fn i (str "w t w " (if (odd? (floor (/ x i))) "t " "f "))) [1 2 4 8 16 32 64 128])) ";")) (range 128)))))\n'
wrap={'trivial':trivial,'insitux':insitux}
rows=[('trivial','Trivial','Hakerh400 / QuickJS','esolangs.org/wiki/Trivial',('main io = io out; out w r = w t w t w f; t x y = x; f x y = y;','\x01'),('main io = io out; out w r = b w b w w f; b w = w t w t; t x y = x; f x y = y;','\x03'),'main x = a;')]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsal-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
