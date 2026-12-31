def serenity(s):
 return '{insts: ["'+s.replace('\\','\\\\').replace('"','\\"')+'" out]}\n'
wrap={'serenity':serenity}
rows=[
 ('serenity','Serenity','Hakerh400 / QuickJS','esolangs.org/wiki/Serenity',('{insts: [6 7 mul 1 str out]}','*'),('{insts: [65 66 2 str out]}','AB'),'{insts: ["bad" out}'),
]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsz-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
