import json
from pathlib import Path
def yalle(s):
 assert s.endswith('\n') and '\r' not in s
 return 'holler\\_'+json.dumps(s[:-1],ensure_ascii=False)+'_/;\n'
wrap={'yalle':yalle}
rows=[('yalle','Yalle','yalle',(r'tag x -= 0; iffin (x == 0) ~~{ holler\_"ok"_/; }','ok\n'),(r'tag x -= 0; till x < 3 ~~{ holler\_x * x_/; x -= x + 1; }','0\n1\n4\n'),r'holler\_"bad_/;')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjseo/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjseo-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
