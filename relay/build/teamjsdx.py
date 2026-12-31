import json
from pathlib import Path
def prosetk(s):
 assert s.endswith('\n') and '\r' not in s
 return 'print '+json.dumps(s[:-1],ensure_ascii=False)+'\n'
wrap={'prosetk':prosetk}
rows=[('prosetk','Prose (Travis Kohlbeck)','prose-lang',('function add takes x, y\n  return x + y\nprint add 6, 36','42\n'),('word is "a😀z"\nprint word.2\nprint length word','😀\n3\n'),'print "hi')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsdx/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsdx-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
