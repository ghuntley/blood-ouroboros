from json import dumps
def q(s):
 assert s.isascii() and s.endswith('\n')
 return dumps(s[:-1])
wrap={'rizz':lambda s:'yo fam\nspill '+q(s)+'\npeace out\n','tod':lambda s:'log('+q(s)+');\n','structs':lambda s:'say '+q(s)+'\n','rubric':lambda s:'display('+q(s)+');\n','petcare':lambda s:'show '+q(s)+';\n'}
rows=[
 ('rizz','RizzScript','rizzscript',('yo fam\nspill 6*7\npeace out','42\n'),('yo fam\nspill "hi" + "!"\npeace out','hi!\n'),'spill 6*7'),
 ('tod','Tod','todlang',('let x=6;log(x*7);','42\n'),('log("hi"+"!");','hi!\n'),'log(;'),
 ('structs','StructScript','structscript',('say 6*7','42\n'),('say "hi" + "!"','hi!\n'),'say missing_variable'),
 ('rubric','Rubric','rubric-lang',('display(6*7);','42\n'),('display("hi"+"!");','hi!\n'),'display(;'),
 ('petcare','PetCareScript','petcarescript',('show 6*7;','42\n'),('show "hi"+"!";','hi!\n'),'show "oops;')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsbi-'+n+'.js'],[a,b],'npmjs.com/package/'+pkg)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
