import json
from pathlib import Path
def nodeon(s):
 assert s.endswith('\n')
 return "print('"+s[:-1].replace('\\','\\\\').replace("'","\\'").replace('\n','\\n')+"')\n"
wrap={'nodeon':nodeon}
rows=[('nodeon','Nodeon','nodeon-lang',('print(6*7)','42\n'),('fn square(x) { x*x }\nprint(square(11))','121\n'),'print(')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsgp/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsgp-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
