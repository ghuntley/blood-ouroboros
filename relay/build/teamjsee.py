import json
from pathlib import Path
def simpleken(s):
 assert s.endswith('\n') and '"' not in s
 return 'print("'+s[:-1]+'"); \n'
wrap={'simpleken':simpleken}
rows=[('simpleken','SimpleScript (keny343)','simplescript',('let a=6; print(a*7);','42\n'),('let n = 0; while(n<3){print(n);n=n+1;}','0\n1\n2\n'),'print("bad;')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsee/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsee-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
