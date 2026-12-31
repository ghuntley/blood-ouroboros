import json
from pathlib import Path
import teamjsar
def progeny(s):
 assert s.endswith('\n') and '"' not in s
 x=teamjsar.Program('show "'+s[:-1]+'"\n')
 x.target=s.target
 return x
def verdict(item):
 base=teamjsar.verdict(item)
 assert base.startswith('print("') and base.endswith('0")\n')
 return 'print("show \\"'+base[7:-3]+'\\\"")\n'
wrap={'progeny':progeny,'verdict':verdict}
rows=[('progeny','Progeny','progeny',('show 6*7','42\n'),('x = 13\nshow x+2','15\n'),'show (1+ )')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsfr/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsfr-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
