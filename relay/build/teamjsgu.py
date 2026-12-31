import json
from pathlib import Path
def sanskriti(s):
 return "mudranam('' + "+json.dumps(s,ensure_ascii=False).replace('=','\\x3d').replace('{','\\x7b')+')\n'
wrap={'sanskriti':sanskriti}
rows=[('sanskriti','Sanskriti','sanskriti',('mudranam(6*7)','42'),('x = 12\nmudranam(x)','12'),'mudranam(')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsgu/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsgu-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
