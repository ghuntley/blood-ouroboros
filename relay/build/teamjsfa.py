import json
from pathlib import Path
def source(s):
 return 'module app\nfn main() -> int {\n '+s+'\n return 0\n}\n'
def anpl(s):
 assert s.endswith('\n')
 return source('print('+json.dumps(s[:-1],ensure_ascii=False)+')')
wrap={'anpl':anpl}
rows=[('anpl','ANPL','anpl',(source('print(6*7)'), '42\n'),(source('let n = 5\n print(n+n)'), '10\n'),source('print("bad)'))]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsfa/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsfa-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
