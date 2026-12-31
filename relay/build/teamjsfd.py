import json
from pathlib import Path
def xae(s):
 assert s.endswith('\n') and '\r' not in s
 return 'say '+json.dumps(s[:-1],ensure_ascii=False)+'\n'
wrap={'xae':xae}
rows=[('xae','Xae','xae',('let x = 6\nsay x * 7','42\n'),('fn f(x) {\n guard x is number\n return x + 1\n}\nsay f(8)','9\n'),'say "bad')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsfd/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsfd-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
