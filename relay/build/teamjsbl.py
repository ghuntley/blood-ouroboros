from json import dumps
def q(s):
 assert s.isascii() and s.endswith('\n')
 return dumps(s[:-1])
def jojo(s):
 assert s.isascii() and s.endswith('\n')
 v=''.join(('\\x%02x'%ord(c)) if c in '\'"{}$\\\n\r\t' else c for c in s[:-1])
 return 'fn put(x) = console.log(x)\nput("'+v+'")\n'
wrap={'paw':lambda s:'echo '+q(s)+'\n','calvin':lambda s:'(log '+q(s)+')\n','jojo':jojo}
rows=[
 ('calvin','Calvin','calvin-lang',('(log (* 6 7))','42\n'),('(log "hi")','hi\n'),'(log ('),
 ('paw','PawScript','pawscript',('macro greet (echo "world");greet','world\n'),('echo "hi,world"','hi,world\n'),'bad'),
 ('jojo','JojoScript','@panagos/jojoscript',('fn double(x) = x*2\nconsole.log(double(21))','42\n'),('fn show(x) { console.log(x) }\nshow("hi")','hi\n'),'fn show(')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsbl-'+n+'.js'],[a,b],'npmjs.com/package/'+pkg)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
