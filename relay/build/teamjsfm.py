import json
from pathlib import Path
def pencil(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and '`' not in s and not s[:-1].endswith('\\')
 return 'console `'+s[:-1]+'`;\n'
wrap={'pencil':pencil}
rows=[('pencil','Pencil','pencil',('let @x = 11; console @x+1;','12\n'),('console 6*7;','42\n'),'console "bad;')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsfm/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsfm-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
