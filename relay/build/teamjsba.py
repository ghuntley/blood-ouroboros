from json import dumps
def call(fn,s):
 assert s.endswith('\n') and s.isascii()
 return fn+'('+dumps(s[:-1])+')\n'
rows=[
 ('jambo','JamboScript','jamboscript','andika','kazi mara(x) { rudisha x * 2 }\nandika(mara(21))'),
 ('hokkien','Hokkien Script','hokkien-script','kong','co add(a,b) { tui a+b }\nkong(add(40,2))'),
 ('mallu','MalluScript','malluscript','parayu','pani twice(x) { thirichu x*2 }\nparayu(twice(21))'),
 ('rio','Rio','riojs','print','f = x -> x * 2\nprint(f(21))')]
wrap={n:lambda s,f=f:call(f,s) for n,_,_,f,_ in rows}
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def examples(f,src):return [(src+'\n','42\n'),(f+'("hi" + "!")\n','hi!\n')]
def register(reg):
 for n,_,pkg,f,s in rows:reg(n,'qjs',['--std','--script','/tools/teamjsba-'+n+'.js'],examples(f,s),'npmjs.com/package/'+pkg)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,_,_,f,_ in rows:
  p=sp.run(command(n),input=(f+'("oops)').encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
