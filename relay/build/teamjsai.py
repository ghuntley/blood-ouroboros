from goteamd import clean
D='__INSERT_TABLE__'
def emit(c):return '('+''.join('*' if ord(c)>>i&1 else '+' for i in range(8))+').%%%%%%%%'
class Program(str):pass
def unleash(s):
 assert s.isascii()
 x=Program(D.join(''.join(map(emit,v)) for v in s.split(D)))
 x.target=s
 return x
def jsonnet(item):
 left,right=item.target.split(D)
 table=clean(D)
 for c in '0123456789abcdefX':
  table="std.strReplace("+table+","+clean(c)+","+clean(emit(c))+")"
 return "local t=std.makeArray(128,function(v)'('+std.join('', [if (v >> i) % 2 == 1 then '*' else '+' for i in std.range(0,7)])+').%%%%%%%%'); local f(s)=std.join('', [t[std.codepoint(c)] for c in std.stringChars(s)]); f("+clean(left)+")+"+table+"+f("+clean(right)+")"
wrap={'unleash':unleash,'jsonnet':jsonnet}
rows=[('unleash','Unleash','Hakerh400 / QuickJS','esolangs.org/wiki/Unleash',('(*+).+%%%','\x03'),('((+*++++*+).%%%%%%%%)%','B'),'(*')]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsai-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
