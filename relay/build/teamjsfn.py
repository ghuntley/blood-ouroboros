import json
from pathlib import Path
setup='--start setup\nPre Printing Commands: The moon\nPrint Commands: reveals\n--end setup\nThe moon reveals '
def poet(s):
 assert s.endswith('\n') and not any(c in s[:-1] for c in '\n()')
 import teamrustm
 x=str.__new__(teamrustm.Tape,setup+'('+s[:-1]+')\n')
 if hasattr(s,'target'):x.target=s.target
 return x
def koto(s):
 import teamrustm
 return teamrustm.koto(s).replace(json.dumps('present "'),json.dumps(setup+'(present "')).replace(json.dumps('."\n'),json.dumps('.")\n'))
wrap={'poet':poet,'koto':koto}
rows=[('poet','Poet','poet',(poet('Hello\n'),'Hello\n'),(poet('moonrise\n').replace('moon','sun').replace('reveals','brings'),'sunrise\n'),setup+'missing')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsfn/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsfn-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
