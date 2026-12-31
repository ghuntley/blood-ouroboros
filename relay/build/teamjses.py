import json
from pathlib import Path
def hexlang(s):
 assert s.endswith('\n') and '\r' not in s
 return 'whisper('+json.dumps(s[:-1],ensure_ascii=False)+');\n'
wrap={'hexlang':hexlang}
rows=[('hexlang','HexLang','hexlang',('ritual add(a,b) { offer a+b; } whisper(add(17,25));','42\n'),('summon i=1; repeat i<4 { whisper(i); i=i+1; }','1\n2\n3\n'),'whisper("bad);')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjses/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjses-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
