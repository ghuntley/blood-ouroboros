import json
from pathlib import Path
def lumendere(s):
 assert s.endswith('\n') and '\r' not in s
 return 'print('+json.dumps(s[:-1],ensure_ascii=False)+');\n'
wrap={'lumendere':lumendere}
fib='fn fib(n) { if(n < 2){return n;} return fib(n-1) + fib(n-2); } print(fib(10));'
counter='fn makeCounter() { let count = 0; return fn() { count = count + 1; return count; }; } let next = makeCounter(); print(next()); print(next());'
rows=[('lumendere','Lumen (Dere752)','lumen-lang',(fib,'55\n'),(counter,'1\n2\n'),'print("bad);')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsej/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsej-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
