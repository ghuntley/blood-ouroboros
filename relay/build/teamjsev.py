import json
from pathlib import Path
def literal(s):
 assert s.endswith('\n') and '\r' not in s
 return json.dumps(s[:-1],ensure_ascii=False)
wrap={'barkscript':lambda s:'woof '+literal(s).replace('{',r'\{')+'\n','zz':lambda s:'print('+literal(s)+')\n'}
rows=[('barkscript','BarkScript','barkscript',('sit t = 6\nwoof t * 7','42\n'),('again 3\n woof "hi"\nend','hi\nhi\nhi\n'),'woof "bad'),('zz','ZZ','zz',('i~count = 0\n@(count < 3)\n print(count)\n count = count + 1\n;','0\n1\n2\n'),('print(12*4)','48\n'),'print("bad)')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsev/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsev-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
