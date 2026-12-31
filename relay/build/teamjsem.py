import json
from pathlib import Path
def script(line):return "PROLOGUE\n"+line+"\nEND OF PROLOGUE\n\nACT 1\n\nEND OF ACT\n\nEPILOGUE\n\nFIN\n"
def blvd(s):
 assert s.endswith('\n') and '\r' not in s
 v=json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace(r'\"',r'\x22').replace('--',r'\x2d\x2d')
 return script('say "'+v+'"--')
wrap={'blvd':blvd}
rows=[('blvd','blvd','blvd',(script('CAST number x as 1--\nPERFORM x is 1:\nRECAST x as x + 1--\nsay x--'),'2\n'),(script('CAST boolean y as 1==2--\nsay y--'),'false\n'),script('say "bad--'))]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsem/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsem-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
