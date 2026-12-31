from pathlib import Path
import json
def caju(s):
 assert s.endswith('\n')
 v=''.join('\\x%02x'%ord(c) if c in "\\'\"" or ord(c) in (96,36,123,125) or ord(c)<32 else c for c in s[:-1])
 return 'print("'+v+'")\n'
def parithi(s):
 assert '"' not in s and s.endswith('\n') and '\n' not in s[:-1]
 return 'say "'+s[:-1]+'"\n'
def kaviel(s):
 assert s.endswith('\n')
 return 'print '+json.dumps(s[:-1],ensure_ascii=False)+'\nend\n'
wrap={'kaviel':kaviel,'parithi':parithi,'caju':caju}
rows=[('kaviel','Kaviel','kaviel',('print 6*7\nend','42\n'),('print "hi"\nend','hi\n'),'print ('),('caju','Caju','cajulang',('print(6*7)','42\n'),('fn greet(name: str) -> str {return "Hello, " + name + "!"}\nprint(greet("world"))','Hello, world!\n'),'print(()'),('parithi','Parithi','parithi-programming-language',('say 6*7','42\n'),('hold age = 5\nif age is at least 1\n    say "hi"\nend if','hi\n'),'say (')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsck/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsck-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
