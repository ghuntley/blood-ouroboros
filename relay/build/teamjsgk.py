import json
from pathlib import Path
def modilang(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 return 'namaste mann_ki_baat('+json.dumps(s[:-1],ensure_ascii=False)+'); jai_hind\n'
wrap={'modilang':modilang}
rows=[('modilang','Modi Lang','modi-lang',('namaste mann_ki_baat(6*7); jai_hind','42\n'),('namaste modi x=11;mann_ki_baat(x+1); jai_hind','12\n'),'namaste mann_ki_baat(" jai_hind')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsgk/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsgk-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
