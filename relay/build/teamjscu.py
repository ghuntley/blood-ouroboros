from pathlib import Path
import json
def raw(s):
 assert s.endswith('\n') and '"' not in s
 return 'print("'+s[:-1]+'")\n'
def dante(s):
 assert s.endswith('\n')
 return 'scrivi '+json.dumps(s[:-1],ensure_ascii=False)+'\n'
wrap={'dante':dante,'celed':raw}
rows=[('dante','Dante','dante',('x = 6\nse x > 0 { scrivi x*7 }','42\n'),('scrivi "hi"','hi\n'),'scrivi ('),('celed','Celed','celed',('x := 6\nif (x > 0) { print(x*7) }','42\n'),('print("hi")','hi\n'),'print(()')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjscu/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjscu-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
