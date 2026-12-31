from teamjsb import fmt
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
def closure(n,k):return '('+''.join('(()0)' if n>>i&1 else '(0())' for i in range(k))+'0)'
defs=[closure(ord(c),8) for c in alpha]+[closure(n,4) for n in range(16)]
prefix='('*len(defs)
suffix='(0)'+''.join(')'+f for f in defs)
def emit(c):
 if c in alpha:return str(alpha.index(c))+' '
 return f'{len(alpha)+ord(c)%16} {len(alpha)+ord(c)//16} '
class Program(str):pass
def functasy(s):
 assert s.isascii()
 x=Program(prefix+D.join(''.join(map(emit,v)) for v in s.split(D))+suffix)
 x.target=s
 return x
def tide(item):
 s=item.target
 chars=set(s.replace(D,'')+alpha)
 a,b=[c for c in '?|^@%$#~GKO' if c not in chars][:2]
 x=fmt(s)
 defer=' 0123456789'
 def sub(x,c,v):return 'replace('+x+','+fmt(c)+','+fmt(v)+')'
 for i,c in enumerate(defer):x=sub(x,c,a+b*i)
 for c in sorted(chars-set(defer)):x=sub(x,c,emit(c))
 for i in reversed(range(len(defer))):x=sub(x,a+b*i,emit(defer[i]))
 return 'print("'+prefix+'" + '+x+' + "'+suffix+'")'
wrap={'functasy':functasy,'tide':tide}
rows=[('functasy','Functasy','Hakerh400 / QuickJS','esolangs.org/wiki/Functasy',('(()0)(0())(()0)(0)','\x05'),('(0())(()0)(0())(0)','\x02'),'0')]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsas-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
