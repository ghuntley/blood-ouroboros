import json
from pathlib import Path
def mazhar(s):
 assert s.endswith('\n')
 return 'mazharSay '+json.dumps(s[:-1],ensure_ascii=False)+';\n'
wrap={'mazhar':mazhar}
rows=[('mazhar','MazharJS','mazhar',('mazharSay 6 * 7;','42\n'),('mazharLet x=11;mazharSay(x+1);','12\n'),'mazharSay "')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsgh/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsgh-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
