import json
from pathlib import Path
def tsumu(s):
 assert s.endswith('\n')
 payload=json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace(r'\"',r'\u0022').replace("'",r'\u0027').replace('{','\\{').replace('}','\\}')
 return "print('"+payload+"')\n"
wrap={'tsumu':tsumu}
rows=[('tsumu','Tsumu','tsumu',('let x = 10\nprint(x+1)','11\n'),('print(6*7)','42\n'),'print("bad)')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsfk/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsfk-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
