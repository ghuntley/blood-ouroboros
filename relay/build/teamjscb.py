from pathlib import Path
import json,re
def nothscript(s):
 assert s.endswith('\n') and '`' not in s and not re.search(r'{[A-Za-z_][A-Za-z_0-9]*}',s)
 return 'print `'+s[:-1]+'`;\n'
def verbena(s):
 assert s.endswith('\n')
 v=''.join('\\x%02x'%ord(c) if c in "\\'\"#{}[]" or ord(c)<32 else c for c in s[:-1])
 return "print '"+v+"'\n"
def bhanai(s):
 assert s.endswith('\n') and '"' not in s and '#' not in s and 'tippani' not in s
 return 'bhanai("'+s[:-1]+'")\n'
wrap={'nothscript':nothscript,'verbena':verbena,'bhanai':bhanai}
rows=[
 ('nothscript','NothScript','nothscript',('print 6*7;','42\n'),('print "hi";','hi\n'),'print (;'),
 ('verbena','Verbena','verbena',('print 6*7','42\n'),('print "hi"','hi\n'),'print ('),
 ('bhanai','Bhanai','bhanai',('bhanai(6+7)','13\n'),('bhanai("hi")','hi\n'),'bhanai(()')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjscb/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjscb-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
