import json
from pathlib import Path
def snackscript(s):
 assert s.endswith('\n') and '\r' not in s
 v=json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace(r'\"',r'\x22')
 return '🍽️ "'+v+'"\n'
wrap={'snackscript':snackscript}
rows=[('snackscript','SnackScript','snackscript',('🍽️ 6*7','42\n'),('🍥 i in 1...3: 🍽️ i ;','1\n2\n3\n'),'🍽️ "oops')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjseq/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjseq-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
