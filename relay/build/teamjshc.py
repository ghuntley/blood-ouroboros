import json
from pathlib import Path
def badlanguage(s):
 assert s.endswith('\n') and '"' not in s and '\n' not in s[:-1]
 return '(print "'+s[:-1]+'")\n'
wrap={'badlanguage':badlanguage}
rows=[('badlanguage','badlanguage','badlanguage',('(print (* 6 7))','42\n'),('(do (set x 11) (print (+ (get x) 1)))','12\n'),'(print (+ 1))')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjshc/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjshc-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)

def lispia(s):
 assert s.startswith('(print "') and s.endswith('")\n') and '\n' not in s[:-1] and '\\' not in s
 return "(display '"+s[:-1]+")(newline)\n"
