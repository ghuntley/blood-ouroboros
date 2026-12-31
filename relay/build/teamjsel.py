import json
from pathlib import Path
def paniclang(s):
 assert s.endswith('\n') and '\r' not in s
 t=json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace(r'\"',r'\x22')
 return 'p("'+t+'")\n'
wrap={'paniclang':paniclang}
fact='f factorial(n int) -> int { if n = 0 or n = 1 { r 1 } r n*factorial(n-1) } p(factorial(5))'
rows=[('paniclang','PANIC','panic',(fact,'120\n'),('p(6*7)','42\n'),'p("oops')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsel/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsel-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
