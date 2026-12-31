import json
from pathlib import Path
def cuttingchai(s):
 assert s.endswith('\n')
 return 'chaiprint "'+json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace('\\"','\\x22')+'"\n'
wrap={'cuttingchai':cuttingchai}
rows=[('cuttingchai','CuttingChai','cuttingchai',('chaiprint 42\n','42\n'),('chaistring name = "Kashyap"\nchaiprint name\n','Kashyap\n'),'chaiprint missing\n')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsgo/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsgo-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
