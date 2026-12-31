from pathlib import Path
import json
def gurindam(s):
 assert s.endswith('\n')
 v=s[:-1].replace('\\','\\\\').replace('"',r'\u0022').replace("'",r'\u0027').replace('\n',r'\n')
 return "cakap('"+v+"')\n"
def turkey(s):
 assert s.endswith('\n') and '"' not in s
 return 'print("'+s[:-1]+'")\n'
wrap={'turkey':turkey,'gurindam':gurindam}
rows=[('turkey','Turkey','turkey-lang',('print(35+7)','42\n'),('print("hi")','hi\n'),'print(()'),('gurindam','Gurindam','gurindam',('cakap(6*7)','42\n'),('cakap("hi")','hi\n'),'cakap(()')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjscn/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjscn-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
