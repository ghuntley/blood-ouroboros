from json import dumps as q
D='__INSERT_TABLE__'
def nest(s,end):return ''.join(f'b{ord(c)}(' for c in s)+end+')'*len(s)
def expand(d):return nest(d,'tail')
def byte(i):return f'b{i}(&x):'+''.join('1('+bit+'(' for bit in f'{i:08b}'[::-1])+'x'+')'*16
class Program(str):pass
def semper(s):
 assert s.isascii()
 a,b=s.split(D)
 x=Program('main(&x):'+nest(a,'table')+' table:'+D+' tail:'+nest(b,'0(x)')+' '+' '.join(map(byte,range(128))))
 x.target=s
 return x
def pogo(item):
 a,b=item.target.split(D)
 # Keep runs of escaped backslashes out of the PogoScript lexer.
 # Every marker lies outside the archive alphabet [0-9a-fX].
 m=next((c for c in 'ZYWVUTSRQPNMLKJIHGF~^@' if c not in a+b),None)
 segments=q([a,D,b])
 if m:
  segments=q([a.replace(chr(92),m),D,b.replace(chr(92),m)])
  segments+='.map(@(t) @{ t.replaceAll("'+m+'", '+q(chr(92))+') })'
 return 'if (true) @{ '+segments+'.map(@(s,i) @{ ["main(&x):"," table:"," tail:"].at(i) + s.split("").map(@(c) @{ "b" + c.charCodeAt(0) + "(" }).join("") + ["table","tail","0(x)"].at(i) + ")".repeat(s.length) }).join("") + " " + [0..127].map(@(n) @{ "b" + n + "(&x):" + n.toString(2).padStart(8,"0").split("").reverse().map(@(k) @{ "1(" + k + "(" }).join("") + "x" + ")".repeat(16) }).join(" ") }'
wrap={'semper':semper,'pogo':pogo}
rows=[('semper','Semper dissolubilis','Hakerh400 / QuickJS','esolangs.org/wiki/Semper_dissolubilis',('main(&x):b(b(0(x))) b(&x):1(1(x))','\x03'),('main(&x):f(yes) f(no):1(0(0(x))) f(yes):1(1(0(x)))','\x01'),'main(&x):')]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsak-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
