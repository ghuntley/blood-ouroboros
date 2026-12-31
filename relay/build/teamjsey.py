import json
from pathlib import Path
def tscript(s):
 assert s.endswith('\n') and '\r' not in s
 data=s[:-1]
 ops=[]
 for n in (256,16,1):
  key='~W'+str(n)+'Z'
  value='\\'*n
  assert key not in data
  if value in data:
   data=data.replace(value,key)
   ops.append('.replace('+json.dumps(key)+','+json.dumps(value)+')')
 return 'print('+json.dumps(data,ensure_ascii=False)+''.join(ops)+');\n'
wrap={'tscript':tscript}
rows=[('tscript','TScript','tscript',('var x=6; print(x*7);','42\n'),('for var x in 0:3 do print(x);','0\n1\n2\n'),'print("bad);')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsey/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsey-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
