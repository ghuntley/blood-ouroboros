import json
from pathlib import Path
import teamjsfx
def program(s):
 return 'nora.main {\n'+s+'\n}\n'
def nora(s):
 assert s.endswith('\n') and not any(c in s[:-1] for c in ['\n','{','}','//','/*'])
 return program('display("'+s[:-1]+'");')
def azkal(s):
 return teamjsfx.azkal(s).replace('/',r'\/')
wrap={'nora':nora,'azkal':azkal}
rows=[('nora','Nora','nora-lang',(program('nxt.int x = 6 * 7;\ndisplay(x);'),'42\n'),(program('display("hello");'),'hello\n'),program('display(missing);'))]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsgb/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsgb-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
