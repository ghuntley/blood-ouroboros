import json
from functools import lru_cache
D='__INSERT_TABLE__'
@lru_cache(maxsize=128)
def emit(c):return ''.join(b+' ' for b in f'{ord(c):08b}'[::-1])
class Program(str):pass
def bullean(s):
 assert s.isascii()
 x=Program(D.join(''.join(map(emit,v)) for v in s.split(D)))
 x.target=s
 return x
def wisp(item):
 return '(let [x (.join (Array.from '+json.dumps(item.target)+' (fn [c] (+ (.join (.reverse (.split (.padStart (.toString (.charCodeAt c 0) 2) 8 "0") "")) " ") " "))) "")] x)'
wrap={'bullean':bullean}
rows=[('bullean','Bullean','Hakerh400 / QuickJS (upstream WIP)','github.com/Hakerh400/esolangs/tree/ea6474c39be47e9aa20e82841f081a5e454865f2/src/langs/bullean',('(1 0 0 0 0 0 1 0)(1~)*','A'),('(0 1 0 0 0 0 1 0)(1)1--~','B'),'10 (01)')]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsav-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
