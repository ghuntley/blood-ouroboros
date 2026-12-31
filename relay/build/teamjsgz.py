import json
from pathlib import Path
def peththascript(s):
 assert s.endswith('\n') and '?' not in s and '\n' not in s[:-1]
 return 'peththa ? keep : bath ? str : kawada ? "'+s[:-1]+'" [log]\n'
wrap={'peththascript':peththascript}
rows=[('peththascript','PeththaScript','peththascript',('peththa ? keep : bath ? int : kawada ? 42 [log]','42\n'),('peththa ? reverse : bath ? str : kawada ? "abc" [log]','cba\n'),'bad')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsgz/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsgz-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
