import json,re
from pathlib import Path
f=r"""func b(n){if n==1{return '\\'};v:=b((n-n%2)/2);if n%2==1{return v+v+'\\'};return v+v};"""
def yjlo(s):
 assert s.endswith('\n') and '\r' not in s
 z=re.split(r'(\\+)',s[:-1])
 def lit(t):return "'" + t.replace('"',r'\u0022').replace("'","\\'").replace('\n','\\n').replace('\t','\\t')+"'"
 return f+''.join('put('+(('b('+str(len(v))+')') if i%2 else lit(v))+');' for i,v in enumerate(z[:-1]) if v)+'print('+lit(z[-1])+')\n'
wrap={'yjlo':yjlo}
rows=[('yjlo','YJLO Script','yjlo-script',('print(6*7)','42\n'),('func twice(x) { return x * 2 }\nprint(twice(9))','18\n'),'print("bad')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsdy/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsdy-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
