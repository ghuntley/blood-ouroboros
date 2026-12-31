import json
from pathlib import Path
def funcity(s):
 assert s.endswith('\n') and '\r' not in s
 marker=next(x for x in ('~','%','&','@',';:;') if x not in s)
 s=s[:-1].replace('\\',marker).replace('{','\\{').replace('}','\\}').replace("'","\\'").replace('\n','\\n')
 return "{{replace '"+marker+"' '\\\\' '"+s+"'}}\n"
wrap={'funcity':funcity}
rows=[('funcity','FunCity','funcity',('{{set fib (fun n (cond (le n 1) n (add (fib (sub n 1)) (fib (sub n 2)))))}}{{fib 9}}','34'),('{{mul 6 7}}\n','42\n'),'{{add 1')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsdw/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsdw-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
