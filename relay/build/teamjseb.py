import json
from pathlib import Path
def kscript(s):
 assert s.endswith('\n') and '\r' not in s
 v=s[:-1].replace('\\','\\\\').replace("'",r'\x27').replace('"',r'\x22').replace('\n','\\n')
 return "< '"+v+"';> console.log \n"
wrap={'kscript':kscript}
rows=[('kscript','KScript','kscript',('< 4\nMath.sqrt\n> console.log\n','2\n'),('< 6\n< _ * 7\n> console.log\n','42\n'),"< 'bad\n> console.log\n")]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjseb/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjseb-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
