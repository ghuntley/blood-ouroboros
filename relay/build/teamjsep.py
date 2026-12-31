import json
from pathlib import Path
def pulsarlang(s):
 assert s.endswith('\n') and '\r' not in s
 v=json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace(r'\"',r'\x22')
 return 'display "'+v+'"\n'
wrap={'pulsarlang':pulsarlang}
rows=[('pulsarlang','Pulsar','pulsar',('let n as number be 42\ndisplay n','42\n'),('let items as list containing number be [1, 2]\ngo through each item in items { display item }','1\n2\n'),'display "oops')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsep/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsep-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
