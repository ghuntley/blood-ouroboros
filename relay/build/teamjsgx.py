import json
from pathlib import Path
def kantalo(s):
 assert s.endswith('\n') and '"' not in s and '\n' not in s[:-1]
 return 'terminal.text("'+s[:-1]+'")\n'
def sanskriti(s):
 body=s.replace('\\','\\\\').replace('"','\\x22').replace("'","\\x27").replace('?','\\x3f').replace('=','\\x3d').replace('{','\\x7b').replace('\n','\\n')
 return "mudranam('"+body+"')\n"
wrap={'kantalo':kantalo}
rows=[('kantalo','Kantalo','kantalo',('terminal.text("hello")','hello\n'),('var.save name = "John"\nterminal.text("Hi -*name*-")','Hi John\n'),'bad')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsgx/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsgx-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
