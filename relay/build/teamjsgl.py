import json
from pathlib import Path
def rizzsharp(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 rest=s[:-1]
 parts=[]
 while rest:
  a,b=rest.find("'"),rest.find('"')
  if a<0:parts.append("'"+rest+"'");break
  if b<0:parts.append('"'+rest+'"');break
  i=max(a,b)
  quote=rest[i]
  while rest[i-1]=="\\":i-=1
  assert i>0
  parts.append(quote+rest[:i]+quote)
  rest=rest[i:]
 return 'alpha '+"+".join(parts)+';\n'
wrap={'rizzsharp':rizzsharp}
rows=[('rizzsharp','Rizz#','rizz-sharp',('alpha 6*7;','42\n'),('fanum_tax x be 11;alpha x+1;','12\n'),'alpha 6*7')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsgl/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsgl-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
