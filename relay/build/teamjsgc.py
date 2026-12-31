import json
from pathlib import Path
def ekush(s):
 assert s.endswith('\n')
 return 'bolo('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'ekush':ekush}
rows=[('ekush','EkushScript','ekushscript',('rakho x = 11\nbolo(x + 1)','12\n'),('bolo(6 * 7)','42\n'),'bolo(7 + )')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsgc/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsgc-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print("PASS malformed",n)
