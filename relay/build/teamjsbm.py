from json import dumps
from pathlib import Path
import json
def lf(s):
 assert s.isascii() and s.endswith('\n')
 return s[:-1]
def tabloid(s):
 return "YOU WON'T WANT TO MISS '"+lf(s).replace("'","\\'")+"'\nPLEASE LIKE AND SUBSCRIBE\n"
wrap={'bns':lambda s:'dekhi '+dumps(lf(s))+'\n','simpli':lambda s:'say '+dumps(lf(s))+'\n','tabloid':tabloid}
rows=[
 ('bns','BN Script','bnscript',('dekhi 6*7','42\n'),('dekhi "hi"','hi\n'),'dekhi ('),
 ('simpli','Simpli','simpli-lang',('say 6 * 7','42\n'),('say "hi"','hi\n'),'say ('),
 ('tabloid','Tabloid','tabloid',("YOU WON'T WANT TO MISS 6 TIMES 7\nPLEASE LIKE AND SUBSCRIBE",'42\n'),("YOU WON'T WANT TO MISS 'hi'\nPLEASE LIKE AND SUBSCRIBE",'hi\n'),'nonsense')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsbm/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsbm-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
