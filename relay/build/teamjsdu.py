from pathlib import Path
import json
def toyelliot(s):
 assert s.endswith('\n') and '"' not in s
 return '[printLine: "'+s[:-1]+'"]\n'
wrap={'toyelliot':toyelliot}
rows=[
 ('toyelliot','Toy (elliotchance)','toy',('a = 6 [printLine: (a * 7)]','42\n'),('[printLine: "hi"]','hi\n'),'[printLine: (]')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsdu/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsdu-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
