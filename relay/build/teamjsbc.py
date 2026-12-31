from json import dumps
def call(fn,s):
 assert s.isascii() and s.endswith('\n')
 return fn+' '+dumps(s[:-1])+'\n'
wrap={'mawa':lambda s:call('cheppu',s),'kimchi':lambda s:call('print',s)}
rows=[
 ('mawa','MawaLang','mawalang',('mawa x = 6\ncheppu x * 7\n','42\n'),('cheppu "hi" + "!"\n','hi!\n'),'cheppu "oops'),
 ('kimchi','KimchiLang','kimchilang',('fn twice(x) { return x * 2 }\nprint twice(21)\n','42\n'),('print "hi" + "!"\n','hi!\n'),'print "bad')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsbc-'+n+'.js'],[a,b],'npmjs.com/package/'+pkg)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
