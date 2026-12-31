from pathlib import Path
import json
def q(s):
 assert s.endswith('\n')
 return json.dumps(s[:-1],ensure_ascii=False)
def til(s):
 assert '{' not in s
 return 'print '+q(s)+'\n'
def fernlang(s):
 assert chr(36)+'{' not in s
 return 'print('+q(s)+')\n'
wrap={'fernlang':fernlang,'sundayiaw':lambda s:'tempo '+q(s)+'\n','pebble':lambda s:'print('+q(s)+');\n','til':til}
rows=[('fernlang','Fern','fern-lang',('fn square(x) => x * x\nprint(square(7))','49\n'),('print("hi")','hi\n'),'print(()'),('sundayiaw','SundaLang (Yiaw)','sundalang',('aya x = 6\nmun x > 0 mimiti\ntempo x * 7\nberes','42\n'),('tempo "hi"','hi\n'),'tempo ('),('pebble','Pebble','pebble',('fn times(a) { return a*7; } print(times(6));','42\n'),('print("hi");','hi\n'),'print(()'),('til','Til','til',('print ([6,7] | sum)','13\n'),('print "hi"','hi\n'),'print (')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsdd/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsdd-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
