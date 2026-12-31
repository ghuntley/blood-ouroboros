import json
from pathlib import Path
import teamjsal
def astra(s):
 assert s.endswith('\n') and '"' not in s
 x=teamjsal.Program('say "'+s[:-1]+'"\n')
 x.target=s.target
 return x
def insitux(item):
 base=teamjsal.insitux(item)
 assert base.startswith('(print (str "') and base.endswith('))\n')
 return '(print (str "say \\"'+base[len('(print (str "'):-3]+' "\\""))\n'
wrap={'astrajs':astra,'insitux':insitux}
rows=[('astrajs','Astra (ARJUNIYYAPPAN)','astra-lang-js',('say 6 * 7','42\n'),('say "hello" + "!"','hello!\n'),'say 7 +')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsfs/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsfs-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
