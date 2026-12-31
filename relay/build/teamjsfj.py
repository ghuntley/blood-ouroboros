import json
from pathlib import Path
def vyzon(s):
 assert s.endswith('\n')
 return "write('"+s[:-1].replace("'", """'+"'"+'""")+"');\n"
wrap={'vyzon':vyzon}
rows=[('vyzon','Vyzon','vyzon',('def f() { return 12; } write(f());','12\n'),('write(6*7);','42\n'),'write("bad);')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsfj/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsfj-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
