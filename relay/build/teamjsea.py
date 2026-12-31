import json
from pathlib import Path
def fn(s):return '(): SysCode { '+s+' return true as SysCode; }\n'
def kanlang(s):
 assert s.endswith('\n')
 return fn('msg := '+json.dumps(s[:-1],ensure_ascii=False)+' as LogMsg; *LogResult;')
wrap={'kanlang':kanlang}
rows=[('kanlang','Kanlang','kanlang',(fn('if true { msg := "yes" as LogMsg; *LogResult; }'),'yes\n'),(fn('for w in ["red","blue"] { msg := w as LogMsg; *LogResult; }'),'red\nblue\n'),'(): SysCode { msg := "bad')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsea/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsea-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
