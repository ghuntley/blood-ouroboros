from goteamd import clean
D='__INSERT_TABLE__'
def emit(c):return ''.join('~0~*' if ord(c)>>i&1 else '~*' for i in range(8))
class Program(str):pass
def phd(s):
 assert s.isascii()
 x=Program(D.join(''.join(map(emit,v)) for v in s.split(D)))
 x.target=s
 return x
def gorilla(item):
 return "if true\n  std.out.puts("+clean(item.target)+".split('').map(#(c) -> c.charCodeAt(0).toString(2).padStart(8,'0').split('').reverse().join('')).join('').split('0').join('~*').split('1').join('~0~*'))"
wrap={'phd':phd,'gorilla':gorilla}
rows=[('phd','PhD','Hakerh400 / QuickJS','esolangs.org/wiki/PhD',('~[~0~*]','\x01'),('~()~*~*~0~*','\x05'),'~(*)')]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsap-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
