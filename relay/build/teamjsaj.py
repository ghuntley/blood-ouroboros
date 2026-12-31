import json
D='__INSERT_TABLE__'
def emit(c):return f'{ord(c):08b}'[::-1]
class Program(str):pass
def grid(s):
 assert all(32<=ord(c)<=126 for c in s)
 x=Program('.'+D.join(''.join(map(emit,v)) for v in s.split(D)))
 x.target=s
 return x
def lits(item):
 chars=json.dumps(''.join(map(chr,range(32,127))))
 return 'let t = map(range(128), (x) -> join(map(range(8), -> str(x >> $ & 1)), "")); str(".", map('+json.dumps(item.target)+', -> t[index-of('+chars+', $) + 32]))'
wrap={'grid':grid,'lits':lits}
rows=[('grid','Grid','Hakerh400 / QuickJS','esolangs.org/wiki/Grid',('b+b?(.10000010)(.01000010)','A'),('x+x-x?(.10000010)(.01000010)','B'),'?')]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsaj-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
