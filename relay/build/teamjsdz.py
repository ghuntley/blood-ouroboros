import json
from pathlib import Path
def berlin(s):
 assert s.endswith('\n')
 t=json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace(r'\"',r'\x22').replace(';',r'\x3b').replace(chr(96),r'\x60').replace('$',r'\x24')
 return 'log("'+t+'")\n'
wrap={'berlin':berlin}
rows=[('berlin','Berlin','berlin-lang',('log(+(2 5))','7\n'),('let([x 6] log(*(x 7)))','42\n'),'log("bad')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsdz/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsdz-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
