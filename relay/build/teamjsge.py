import json
from pathlib import Path
def toadcode(s):
 assert s.endswith('\n')
 rest=s[:-1]
 parts=[]
 while rest:
  a=rest.find("'")
  b=rest.find('"')
  if a<0:parts.append("'"+rest+"'");break
  if b<0:parts.append('"'+rest+'"');break
  i=max(a,b)
  quote=rest[i]
  parts.append(quote+rest[:i]+quote)
  rest=rest[i:]
 return "toad("+"+".join(parts)+");\n"
wrap={'toadcode':toadcode}
rows=[('toadcode','ToadCode','toadcode',('let x = 11; toad(x+1);','12\n'),('toad(6*7);','42\n'),'toad(7+);')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsge/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsge-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
