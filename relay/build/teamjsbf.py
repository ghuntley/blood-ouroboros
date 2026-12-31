from json import dumps
def bhidu(s):
 assert s.endswith('\n') and '\\n' not in s and '\\t' not in s
 return 'chalu kar bhidu bhidu bolta hai('+dumps(s[:-1])+'); khatam bhidu\n'
def myriad(s):
 assert s.endswith('\n')
 return 'print(`'+s[:-1].replace('\\','\\\\').replace('`','` + "`" + `')+'`);\n'
def hindil(s):
 assert s.endswith('\n') and not set('"\\\t%\r').intersection(set(s))
 return ''.join('CHAPO "'+l+'";\n' for l in s[:-1].split('\n'))
def art(s):
 assert s.endswith('\n') and not set('~\\').intersection(s)
 return ''.join('(println (replaceAll "'+l.replace('"','~')+'" "~" (js "String.fromCharCode(34)")))\n' for l in s[:-1].split('\n'))
wrap={'bhidu':bhidu,'myriad':myriad,'hindil':hindil}
rows=[
 ('bhidu','Bhidu','bhidu-lang',('chalu kar bhidu bhidu ye hai x = 6; bhidu bolta hai(x*7); khatam bhidu','42\n'),('chalu kar bhidu bhidu bolta hai("hi"); khatam bhidu','hi\n'),'chalu kar bhidu'),
 ('myriad','Myriad','@coderosh/myriad',('let x=6; print(x*7);','42\n'),('print("hi"+"!");','hi!\n'),'print('),
 ('hindil','HindiLang','hindilang',('MANLO x = 6;\nCHAPO x * 7;\n','42\n'),('CHAPO "hi";\n','hi\n'),'CHAPO "oops\n')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsbf-'+n+'.js'],[a,b],'npmjs.com/package/'+pkg)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
