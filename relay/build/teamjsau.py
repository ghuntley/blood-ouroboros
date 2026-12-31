import json
from functools import lru_cache
D='__INSERT_TABLE__'
@lru_cache(maxsize=128)
def emit(c):return ''.join('1'+b for b in f'{ord(c):08b}'[::-1])
class Program(str):pass
def pove(s):
 assert s.isascii()
 x=Program(D.join(''.join(map(emit,v)) for v in s.split(D))+'.')
 x.target=s
 return x
def sibilant(item):
 return '(std.out.puts (+ (.join (Array.from '+json.dumps(item.target)+' (lambda (c) (+ "1" (.join (.reverse (.split (.padStart (.toString (.charCodeAt c 0) 2) 8 "0") "")) "1")))) "") "."))'
wrap={'pove':pove}
rows=[('pove','Мне с тобою так повезло','Hakerh400 / QuickJS','github.com/Hakerh400/esolangs/tree/ea6474c39be47e9aa20e82841f081a5e454865f2/src/langs/povezlo',('1110.','\x01'),('@1111.0011.|','\x0c'),'@XXX')]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsau-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
