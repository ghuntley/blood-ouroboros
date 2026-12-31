import json
from pathlib import Path
def himanshu(s):
 assert s.endswith('\n') and '"' not in s and '\n' not in s[:-1]
 return 'dikha "'+s[:-1]+'"\n'
def lollang(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 body=s[:-1].replace('\\','\\\\').replace('"','\\x22').replace("'","\\x27")
 return "haha emit(x){xd(x);}emit('"+body+"');\n"
wrap={'himanshu':himanshu}
rows=[('himanshu','Himanshu','himanshu',('dikha 42','42\n'),('pakad x = 11\ndikha x','11\n'),'dikha')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsgt/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsgt-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
