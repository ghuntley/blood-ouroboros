import json
from pathlib import Path
def meowpp(s):
 return '喵out << '+json.dumps(s,ensure_ascii=False)+';\n'
wrap={'meowpp':meowpp}
rows=[('meowpp','Meow++ (喵++)','meow-plus-plus',('整數 數值 = 6; 喵out << 數值 * 7;', '42'),('整數 平方(整數 x) { 回傳 x * x; } 喵out << 平方(5) << 喵endl;', '25\n'),'喵out << "bad;')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsez/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsez-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
