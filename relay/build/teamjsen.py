import json
from pathlib import Path
def barista(s):
 assert s.endswith('\n') and '\r' not in s
 return 'remake '+json.dumps(s[:-1],ensure_ascii=False)+'\n'
wrap={'barista':barista}
rows=[('barista','Barista','barista',('let x = 20\nx = 40\nremake x','40\n'),('ristretto j espresso [10,20,30] {remake j}','10\n20\n30\n'),'remake "bad')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsen/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsen-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
