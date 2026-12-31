import json
from pathlib import Path
import teamjsgp
def pythar(s):
 assert s.endswith(' \n') and '"' not in s and '\n' not in s[:-1]
 return 'print("'+s[:-2]+'")\n'
def nodeon(s):
 return teamjsgp.nodeon(s).replace('"','\\x22')[:-1]+' \n'
wrap={'pythar':pythar}
rows=[('pythar','Pythar Script','pythar',('print(6*7)','42 \n'),('print("hi")','hi \n'),'print(deleted)')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsha/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsha-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
