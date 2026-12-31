import teamjst
D='__INSERT_TABLE__'
BASE=100000
def dump(s):
 assert s.isascii()
 return ''.join(str(ord(c))+' ' for c in s)
def expand(s):return f'{len(s)+1} [{BASE}] '+dump(s)
def head(i,j):
 assert 0<i<BASE-32 and j>0
 return f'asm {{#{{[0] 1 4 0 12 {BASE-i+1} [6] {i+j+1} -9 3 0 [{BASE-i}] '
class Program(str):pass
def daydream(s):
 a,b=s.split(D)
 x=Program(head(len(a),len(b))+dump(a)+'[5] '+D+dump(b)+'}}\n')
 x.target=s
 return x
def hydro(item):
 a,b=item.target.split(D)
 i,j=len(a),len(b)
 left=teamjst.hydro_single(a+'\n')[12:-2]
 expr=teamjst.hydro_single(D+b+'\n')[12:-2]
 def codes(x):return f"{x}.split('').map(>- c {{ <- c.charCodeAt(0) }}).join(' ')"
 return f"x={expr} console.log('{head(i,j)}'+{codes(left)}+' [5] '+(x.length-{j-1})+' [{BASE}] '+{codes('x')}+' }}}}')\n"
wrap={'daydream':daydream}
rows=[('daydream','Daydream (bytecode)','Hakerh400 / QuickJS','esolangs.org/wiki/Daydream',('asm {#{[0] 1 4 0 16 65 2 -9 17 2 3 0}}','A'),('asm {#{[0] 1 4 0 8 17 4 3 0 [16] 3{66}}}','BBB'),'asm {#{[0]')]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsac-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
