D='__INSERT_TABLE__'
def emit(c):return f'{ord(c):08b}'[::-1]
class Program(str):pass
def realm(s):
 assert s.isascii()
 x=Program(D.join(''.join(map(emit,v)) for v in s.split(D)))
 x.target=s
 return x
wrap={'realm':realm}
rows=[('realm','Realm','Hakerh400 / QuickJS','esolangs.org/wiki/Realm',('0.1(1 0..) 0000010','A'),('0.. 0.1(111) 01000010','B'),')')]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsag-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
