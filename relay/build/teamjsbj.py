from json import dumps
def lf(s):
 assert s.isascii() and s.endswith('\n')
 return s[:-1]
def cajyu(s):
 v=dumps(lf(s))[1:-1].replace("'",r"\'").replace(r'\"',"' + String.fromCharCode(34) + '")
 return "const s: String = '"+v+"'; console.log(s);\n"
def tanzid(s):
 assert '"' not in s
 return 'শুরু\nদেখাও "'+lf(s)+'";\nশেষ\n'
def dtl_line(fn):
 return lambda s:fn(s)+'\n'
wrap={'zap':lambda s:'print('+dumps(lf(s))+')\n','rtj':lambda s:'talk '+dumps(lf(s))+'\n','thenga':lambda s:'para('+dumps(lf(s))+');\n','cajyu':cajyu,'tanzid':tanzid}
rows=[
 ('zap','Zap','zap-language',('print(6*7)','42\n'),('print("hi"+"!")','hi!\n'),'print('),
 ('rtj','Code the Jewels','code-the-jewels',('talk 6*7','42\n'),('talk "hi"+"!"','hi!\n'),'talk "oops'),
 ('thenga','Thenga Lang','thenga-lang',('para(6*7);','42\n'),('para("hi"+"!");','hi!\n'),'para("oops'),
 ('cajyu','Cajyu','cajyu',('const x: Number = 6; console.log(x*7);','42\n'),('const s: String = "hi"; console.log(s+"!");','hi!\n'),'const ;'),
 ('tanzid','Bangla Lang (Tanzid)','bangla-lang-by-tanzid',('শুরু\nদেখাও 6*7;\nশেষ','42\n'),('শুরু\nদেখাও "hi"+"!";\nশেষ','hi!\n'),'শুরু\nদেখাও ;\nশেষ')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsbj-'+n+'.js'],[a,b],'npmjs.com/package/'+pkg)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
