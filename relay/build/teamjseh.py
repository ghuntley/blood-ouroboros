import json,re
from pathlib import Path
def easl(s):
 assert not re.search(r"λ|'\(\s*\)|\(string\s*\)",s)
 assert '@q7' not in s and '@s9' not in s and '\r' not in s
 t=s.replace('\\','@s9').replace('"','@q7')
 assert t.replace('@q7','"').replace('@s9','\\')==s
 return '(display (string-replace (string-replace "'+t+'" "@q7" (string-from-char-code 34) "g") "@s9" (string-from-char-code 92) "g"))\n'
wrap={'easl':easl}
rows=[('easl','EASL','easl',('(display (* 6 7))','42'),('(let twice (lambda (x) (* x 2))) (display (twice 6))','12'),'(display "bad')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjseh/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjseh-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
