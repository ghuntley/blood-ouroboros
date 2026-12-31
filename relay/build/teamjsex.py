import json
from pathlib import Path
def literal(s):
 assert s.endswith('\n') and '\r' not in s
 return json.dumps(s[:-1],ensure_ascii=False)
wrap={'denmoss':lambda s:'for (i in 0..1) { print('+literal(s)+'); }\n','rosewind':lambda s:'print('+literal(s)+');\n'}
rows=[('denmoss','moss (DeNelli-Go)','moss',('fn times(x) { return x*7; } print(times(6));','42\n'),('for (i in 1..4) { print(i); }','1\n2\n3\n'),'print("bad);'),('rosewind','RoseWind','rosewind',('let(t = 6); print(t*7);','42\n'),('let(x=3); if(x>1){print("yes");}','yes\n'),'print("bad);')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsex/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsex-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
