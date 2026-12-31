from pathlib import Path
import json
def kora(s):
 assert s.endswith('\n') and '"' not in s
 return 'print("'+s[:-1]+'")\n'
def velt(s):
 assert s.endswith('\n')
 t=json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace('\\"','\\u0022').replace("'",'\\u0027')
 return "print('"+t+"')\n"
wrap={'kora':kora,'velt':velt}
rows=[('kora','Kora','kora',('int x = 6\nif (x > 0) { print(x*7) }','42\n'),('print("hi")','hi\n'),'print(()'),('velt','Velt','velt',('fn times(a) { return a * 7 }\nprint(times(6))','42\n'),('print("hi")','hi\n'),'print(()')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjscv/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjscv-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
