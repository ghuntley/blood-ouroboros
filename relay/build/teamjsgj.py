import json
from pathlib import Path
def genzmridha(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 return 'yap "'+s[:-1]+'"\n'
wrap={'genzmridha':genzmridha}
rows=[('genzmridha','GenZLang (Sanglap Mridha)','genzlang',('yap 6 * 7','42\n'),('skibidi x = 11\nyap x','11\n'),'bad')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsgj/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsgj-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
