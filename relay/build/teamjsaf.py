from goteamx import single
D='__INSERT_TABLE__'
def emit(c):return f'{ord(c):08b}'[::-1]
class Program(str):pass
def sunrise(s):
 assert s.isascii()
 x=Program('/-'+D.join(''.join(map(emit,v)) for v in s.split(D))+'\n')
 x.target=s
 return x
def imba(item):
 return "console.log '/-'+ "+single(item.target)+".split('').map(do |c| c.charCodeAt(0).toString(2).padStart(8,'0').split('').reverse().join('')).join('')\n"
wrap={'sunrise':sunrise,'imba':imba}
rows=[('sunrise','Golden sunrise','Hakerh400 / QuickJS','esolangs.org/wiki/Golden_sunrise',('x-~x0000010 #-/','A'),('0-(1) 1-01000010 #-/','B'),'/-a')]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsaf-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
