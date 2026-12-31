import json
from pathlib import Path
def seira(s):
 assert s.endswith('\n')
 return 'fn main() {\n println('+json.dumps(s[:-1],ensure_ascii=False)+')\n}\n'
wrap={'seira':seira}
rows=[('seira','Seira','seira',('fn main() {\n println(6*7)\n}','42\n'),('fn main() {\n n = 10\nprintln(n+1)\n}','11\n'),'fn main() {\n println("bad)\n}')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsfg/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsfg-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
