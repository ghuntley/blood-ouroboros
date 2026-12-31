from pathlib import Path
import json
def voidcore(s):
 assert '"' not in s and s.endswith('\n')
 return '"'+s[:-1]+'" →\n'
def kova(s):
 assert s.endswith('\n') and 'ii000ii' not in s and ':!' not in s
 t=s[:-1].replace('\\',':!').replace("'","\\'").replace('"','ii000ii').replace('\n',r'\n')
 return "print(join(split(join(split('"+t+"',':!'),'\\\\'),'ii000ii'),split(toJSON(''),'')[0]))\n"
wrap={'kova':kova,'voidcore':voidcore}
rows=[('kova','Kova','kova',('fn f(n) { if n <= 1 { return 1 }\nreturn n * f(n-1) }\nprint(f(5))','120\n'),('print("hi")','hi\n'),'print(()'),('voidcore','Void','void-core',('x ← 1 ∀ i ∈ {6,7} { x ← x * i } x →','42\n'),('"hi" →','hi\n'),'x ← [6,7]')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjscy/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjscy-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
