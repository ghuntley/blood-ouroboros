import json
from pathlib import Path
def mere(s):
 assert s.startswith('"') and s.endswith('"\n')
 return 'print('+json.dumps(s[1:-2],ensure_ascii=False)+')\n'
wrap={'mere':mere}
rows=[('mere','Mere','mere-lang',('let x: String = "abc"\nprint(x)','"abc"\n'),('print("a"+"b")','"ab"\n'),'print("bad)')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsfy/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsfy-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
