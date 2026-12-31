def raw(s):
 assert '"' not in s and s.endswith('\n')
 return '"'+s[:-1]+'"'
def alka(s):
 assert '\\n' not in s
 return 'mostrar '+raw(s)+'\n'
wrap={'alka':alka,'zipzap':lambda s:'zap zup '+raw(s)+' blab\n'}
rows=[
 ('alka','Alka','alka-lang','npmjs.com/package/alka-lang',('mostrar 6*7','42\n'),('mostrar (1+2)*2','6\n'),'mostrar ('),
 ('zipzap','ZipZap','zipzap-lang','npmjs.com/package/zipzap-lang',('zap zup "a" + "b" blab','ab\n'),('zob name zep zup "Joe" blab zap zup "hi " + name blab','hi Joe\n'),'zap zup ('),
]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsl-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
