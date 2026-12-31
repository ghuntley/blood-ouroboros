import json
from pathlib import Path
def eaglescript(s):
 assert s.endswith('\n')
 body=json.dumps(s[:-1],ensure_ascii=False).replace('#','\\x23').replace('$','\\x24')
 return 'konstante data='+body+';shfaq(data);\n'
wrap={'eaglescript':eaglescript}
rows=[('eaglescript','EagleScript','eagle-script',('shfaq(6*7);','42\n'),('leje x = 11;shfaq(x+1);','12\n'),'shfaq("')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsgn/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsgn-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
