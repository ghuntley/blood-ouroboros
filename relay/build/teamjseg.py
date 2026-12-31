import json
from pathlib import Path
def joy(s):
 assert '\r' not in s
 return '"'+s.replace('\\',r'\134').replace('"',r'\"').replace('\n',r'\n').replace('\t',r'\t')+'" putchars.\n'
wrap={'joy':joy}
rows=[('joy','Joy','joy-js',('5 [dup *] i put.','25\n'),('[1 2 3] [2 *] map put.','[2 4 6]\n'),'"bad')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjseg/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjseg-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
