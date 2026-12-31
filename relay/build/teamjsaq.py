from json import dumps
D='__INSERT_TABLE__'
ALPHA='0123456789Xabcdef'
def emit(c):return f'{ord(c):08b}'[::-1]
class Program(str):pass
def rainbow(s):
 assert s.isascii()
 x=Program('1 . . . 1 '+D.join(''.join(map(emit,v)) for v in s.split(D))+' . . . .')
 x.target=s
 return x
def fscript(item):
 s=item.target
 chars=set(s.replace(D,'')+ALPHA)
 a,b=[c for c in 'QZ@%#^~UKGJF' if c not in chars][:2]
 assert all(32<=ord(c)<=126 for c in chars)
 table=''.join(chr(i) if chr(i) not in (a,b) else '!' for i in range(32,127)).replace('0',a).replace('1',b)
 return f'''let t = {dumps(s)} |> String.replace "0" "{a}" |> String.replace "1" "{b}"
let m = {dumps(table)}
let rec bits x n = if n = 0 then "" else String.concat "" [Int.toString (x % 2); bits (x / 2) (n - 1)]
let f s i = String.replace (String.substring i 1 m |> Option.defaultValue "") (bits (i + 32) 8) s
String.concat "" ["1 . . . 1 "; List.fold f t [0..94]; " . . . ."]'''
wrap={'rainbow':rainbow,'fscript':fscript}
rows=[('rainbow','Fading Rainbow','Hakerh400 / QuickJS','esolangs.org/wiki/Fading_Rainbow',('10 . . . 0 0010 1 1000 . . . .','A'),('0 . . . 0 101000010 1 . . .','B'),'..X')]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsaq-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
