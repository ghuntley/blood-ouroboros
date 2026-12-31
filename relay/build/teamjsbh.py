from json import dumps
def lf(s):
 assert s.isascii() and s.endswith('\n')
 return s[:-1]
def noah(s):
 v=dumps(lf(s))[1:-1].replace(r'\"',r'\u0022').replace("'",r'\u0027').replace('{',r'\u007b')
 return "write '"+v+"'\n"
def fefe(s):
 assert '"' not in s
 return 'bork "'+lf(s)+'";\n'
wrap={'ken':lambda s:'print('+dumps(lf(s))+')\n','mini':lambda s:'show '+dumps(lf(s))+'\n','myxo':lambda s:'emit '+dumps(lf(s)).replace('{',r'\{')+'\n','noah':noah,'fefe':fefe}
rows=[
 ('ken','KendalScript','kendalscript',('print(6*7)','42\n'),('print("hi"+"!")','hi!\n'),'print('),
 ('mini','MiniLang (English)','minilang-eng',('show 6*7','42\n'),('show "hi" + "!"','hi!\n'),'show "bad'),
 ('noah','NoahLang','noahlang',('write 6*7','42\n'),('write "hi" + "!"','hi!\n'),'write "bad'),
 ('myxo','Myxo','myxo-lang',('emit 6*7','42\n'),('emit "hi" + "!"','hi!\n'),'emit "bad'),
 ('fefe','FeFe-Script','fefe-script',('fe x = 6; bork x * 7;','42\n'),('bork "hi"+"!";','hi!\n'),'bork "bad')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsbh-'+n+'.js'],[a,b],'npmjs.com/package/'+pkg)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
