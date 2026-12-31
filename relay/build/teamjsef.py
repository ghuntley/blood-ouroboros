import json
from pathlib import Path
def priyoscript(s):
 assert s.endswith('\n') and '"' not in s
 return 'monalisa {priyoTell("'+s[:-1]+'")}\n'
wrap={'priyoscript':priyoscript}
rows=[('priyoscript','PriyoScript','priyoscript',('monalisa {\nlisaaTask add(a,b) { priyoGiveBack a + b } priyoTell(add(21,21))\n}','42\n'),('monalisa {\nlisaaTask series() { prakritiGiveSome 7\n prakritiGiveSome 3 }\npriyoKeep g = series()\npriyoTell(g.next().value)\npriyoTell(g.next().value)\n}','7\n3\n'),'monalisa {priyoTell("bad')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsef/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsef-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
