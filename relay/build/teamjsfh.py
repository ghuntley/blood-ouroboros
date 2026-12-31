import json
from pathlib import Path
def logos(s):
 assert s.endswith('\n')
 return 'emit ≔ console.log('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'logos':logos}
rows=[('logos','Logos','logos',('square ≔ α²\nemit ≔ console.log(square(7))','49\n'),('emit ≔ console.log(6*7)','42\n'),'emit ≔ console.log("bad)')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsfh/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsfh-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
