import json
from pathlib import Path
def mtslang(s):
 assert s.endswith('\n') and '\r' not in s
 return 'println('+json.dumps(s[:-1],ensure_ascii=False)+');\n'
wrap={'mtslang':mtslang}
rows=[('mtslang','ML-Like TinyScript','mts',('let twice = (x) => x * 2; println(twice(21));','42\n'),('let compose = (f, g) => (x) => f(g(x)); let square = (x) => x*x; println(compose(square,square)(2));','16\n'),'println("bad);')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsek/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsek-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
