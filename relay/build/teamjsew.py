import json
from pathlib import Path
def kamasprout(s):
 assert s.endswith('\n') and '\r' not in s
 return 'for i in 0..1 { print('+json.dumps(s[:-1],ensure_ascii=False)+') }\n'
wrap={'kamasprout':kamasprout}
rows=[('kamasprout','Sprout (Kamausi)','sprout',('fn twice(x: int) -> int { x * 2 }\nprint(twice(21))','42\n'),('for i in 0..3 { print(i) }','0\n1\n2\n'),'print("bad)')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsew/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsew-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
