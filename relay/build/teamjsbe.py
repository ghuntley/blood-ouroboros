from json import dumps
def lf(s):
 assert s.isascii() and s.endswith('\n')
 return s[:-1]
def septima(s):
 assert s.isascii()
 return "'"+s.replace("'", """' + "'" + '""")+"'\n"
def simpleline(s):
 assert ' > ' not in s
 return ''.join('|'+line+'| > log\n' for line in lf(s).split('\n'))
def jholey(s):
 assert '"' not in s
 return ''.join('bol "'+line+'"\n' for line in lf(s).split('\n'))
wrap={'bhai':lambda s:'bhai bol '+dumps(lf(s))+';\n','sams':lambda s:'namaskaram\nvadah '+dumps(lf(s))+';\nviramah\n','simpleline':simpleline,'jholey':jholey,'septima':septima}
rows=[
 ('bhai','BhaiLang (Hinglish)','bhailang-hinglish',('bhai ye hai x = 6; bhai bol x * 7;','42\n'),('bhai bol "hi" + "!";','hi!\n'),'bhai bol "bad'),
 ('sams','Samskritam','samskritam-lang',('namaskaram\nmana x = 6; vadah x * 7;\nviramah','42\n'),('namaskaram\nvadah "hi" + "!";\nviramah','hi!\n'),'namaskaram\nvadah "bad'),
 ('simpleline','Simple Line','simpleline',('6 > * 7 > log','42\n'),('|hi| > log','hi\n'),'unknown'),
 ('jholey','JHOLEY','jholey-lang',('rakhdinus x = 6\ngunaideu x 7','42\n'),('yedi 7 thulo 6 bol "yes"','yes\n'),'unknown'),
 ('septima','Septima','septima-lang',('let x = 6\nif(x > 1) 42 else 3','42'),("'hi' + '!'","hi!"),'1+')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsbe-'+n+'.js'],[a,b],'npmjs.com/package/'+pkg)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
