import json
from pathlib import Path
def verion(s):
 assert s.endswith('\n')
 return 'write '+json.dumps(s[:-1],ensure_ascii=False)+'\n'
wrap={'verion':verion}
rows=[('verion','Verion','verion-lang',('set x to 11\nwrite x + 1','12\n'),('write 6 * 7','42\n'),'write "bad')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsfu/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsfu-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
