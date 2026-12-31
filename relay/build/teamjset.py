import json
from pathlib import Path
def literal(s):
 assert s.endswith('\n') and '\r' not in s
 return json.dumps(s[:-1],ensure_ascii=False)
wrap={'hypertalk':lambda s:'answer '+literal(s)+'\n','rulelang':lambda s:'begin !> print('+literal(s)+')\n'}
rows=[('hypertalk','HyperTalk','stacks',('if 7 > 4 then\nanswer "greater"\nend if','greater\n'),('put 2 into x\nrepeat 3 times\nput x + 3 into x\nend repeat\nanswer x','11\n'),'answer "bad'),('rulelang','Rule','rule-lang',('begin -> { 9 5 }\n[num] as n !> print(n)','9\n5\n'),('begin !> print(add(17 25))','42\n'),'begin !> print("bad)')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjset/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjset-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
