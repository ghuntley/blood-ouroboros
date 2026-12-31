import json
from pathlib import Path
def mommyscript(s):
 assert s.endswith('\n')
 return 'remember darling data: sweetheart = '+json.dumps(s[:-1],ensure_ascii=False)+';whisper(data);\n'
wrap={'mommyscript':mommyscript}
rows=[('mommyscript','MommyScript','mommyscript',('remember darling x: number = 6;whisper(x * 7);','42\n'),('let mommy hold y: number = 11;whisper(y+1);','12\n'),'whisper("')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsgm/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsgm-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
