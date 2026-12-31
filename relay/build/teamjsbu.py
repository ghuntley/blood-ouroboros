from pathlib import Path
import json
def tsk(s):
 assert s.endswith('\n')
 v=''.join('\\x%02x'%ord(c) if c in "\\'\"^|/" or ord(c)<32 else c for c in s[:-1])
 return "__external_var('console').log('"+v+"');\n"
def quote(s):
 assert s.endswith('\n')
 return json.dumps(s[:-1],ensure_ascii=False)
wrap={'currant':lambda s:'log('+quote(s)+');\n','tsk':tsk}
rows=[('currant','Currant','currant',('log(6u32 * 7u32);','42\n'),('log("hi");','hi\n'),'log('),('tsk','TSK','tsk',('__external_var("console").log(6*7);','42\n'),('__external_var("console").log(not false);','true\n'),'console.log(')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsbu/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsbu-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
