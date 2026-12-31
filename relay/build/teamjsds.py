from pathlib import Path
import json
def ruscript(s):
 assert s.endswith('\n')
 t=s[:-1]
 assert all(x not in t for x in ['\n','\r','»','/*','\u2028','\u2029'])
 return 'Взять значение «'+t.replace('.','/.')+'» и вывести в журнал.\n'
def karoline(s):
 assert s.endswith('\n')
 return 'print('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'ruscript':ruscript,'karoline':karoline}
rows=[
 ('ruscript','RuScript (Рускрипт)','ruscript',('Взять значение 6 и умножить на 7 и вывести в журнал.','42\n'),('Взять значение «hi» и вывести в журнал.','hi\n'),'Неверно.'),
 ('karoline','Karoline','karoline',('repeat 2 times\n print(6*7)\n*repeat','42\n42\n'),('print("hi")','hi\n'),'print(()')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsds/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsds-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
