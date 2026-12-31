import json
from pathlib import Path
def tersyl(s):
 assert s.endswith('\n')
 return 'main()=print('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'tersyl':tersyl}
rows=[('tersyl','Tersyl','tersyl',('square(x)=x*x\nmain()=print(square(9))','81\n'),('main()=print(6*7)','42\n'),'main()=print("bad)')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsfl/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsfl-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
