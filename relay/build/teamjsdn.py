from pathlib import Path
import json,re
def rue(s):
 assert s.endswith('\n') and '"' not in s and '\n' not in s[:-1]
 return 'use std.print; print("'+s[:-1]+'");\n'
def lemonscript(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 return 'print('+' + '.join("'"+x+"'" if x=='"' else '"'+x+'"' for x in re.split('(")',s[:-1]))+')\n'
def snil(s):
 assert s.endswith('\n') and '\r' not in s
 return 'onyesha '+json.dumps(s[:-1],ensure_ascii=False)+'\n'
wrap={'rue':rue,'lemonscript':lemonscript,'snil':snil}
rows=[('rue','Rue','rue',('use std.print; print(6*7);','42\n'),('use std.print; print("hi");','hi\n'),'use std.print; print(;)'),('lemonscript','LemonScript','lemonscript',('var a = 6\nprint(a*7)','42\n'),('print("hi")','hi\n'),'print(()'),('snil','SNIL','snil-core',('weka a kuwa 6\nonyesha a * 7','42\n'),('onyesha "hi"','hi\n'),'onyesha (')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsdn/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsdn-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
