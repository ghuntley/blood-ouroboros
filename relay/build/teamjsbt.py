from pathlib import Path
import json
def integral(s):
 assert '⌡' not in s and '≤' not in s
 return '⌡'+s+'⌡\n'
wrap={'integral':integral}
rows=[('integral','Integral','integral',('⌡6⌡⌡7⌡↕','42'),('⌡hi⌡','hi'),'R')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsbt/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsbt-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
