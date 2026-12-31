import json
D='__INSERT_TABLE__'
def emit(c):return ''.join('y+y~y+'+'y~'*(b=='1') for b in f'{ord(c):08b}'[::-1])
class Program(str):pass
def unicorn(s):
 assert s.isascii()
 x=Program(D.join(''.join(map(emit,v)) for v in s.split(D)))
 x.target=s
 return x
def cljs(item):
 return '(js/std.out.puts (.join (.split (.join (.split (.join (js/Array.from '+json.dumps(item.target)+' (fn [c] (.join (.reverse (.split (.padStart (.toString (.charCodeAt c 0) 2) 8 "0") "")) ""))) "") "0") "y+y~y+") "1") "y+y~y+y~"))'
wrap={'unicorn':unicorn,'cljs':cljs}
rows=[('unicorn','Hello today I am a unicorn','Local C11 / WASI','esolangs.org/wiki/Hello_today_I_am_a_unicorn',('x~x? T F F: y+ T:y+y~y+y~','\x01'),('y+y~y+y~y-y+','\x00'),'x? bad target')]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,"unicorn",[],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
