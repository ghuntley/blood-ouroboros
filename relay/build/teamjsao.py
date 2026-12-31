from json import dumps
D='__INSERT_TABLE__'
def emit(c):return f'{ord(c):08b}'[::-1]
class Program(str):pass
def gummy(s):
 assert s.isascii()
 x=Program('#.#.'+D.join(''.join(map(emit,v)) for v in s.split(D))+'. .~')
 x.target=s
 return x
def pkl(item):
 return 'answer = "#.#." + '+dumps(item.target)+'.codePoints.map((x) -> x.toRadixString(2).padStart(8,"0").reverse()).join("") + ". .~"'
wrap={'gummy':gummy,'pkl':pkl}
rows=[('gummy','Gummy Bear','Hakerh400 / QuickJS','esolangs.org/wiki/Gummy_Bear',('#.#.1.01000010 1.~','B'),('#.#.00. 00..10000010. .~','A'),'...!')]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsao-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
