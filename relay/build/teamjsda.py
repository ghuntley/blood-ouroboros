from pathlib import Path
import json
def quote(s):
 assert s.endswith('\n')
 return json.dumps(s[:-1],ensure_ascii=False)
def kocha(s):
 assert s.endswith('\n') and '"' not in s
 return 'korsat("'+s[:-1]+'")\n'
def yaarlang(s):
 assert s.endswith('\n') and 'bb000bb' not in s
 t=s[:-1].replace('\\','\\\\').replace('"','bb000bb').replace("'","\\'").replace('\n',r'\n')
 return "shuru karte hai chillao jodo(todo('"+t+"','bb000bb'),shabd([''])[1]) khatam tata bye bye\n"
def lim(s):
 assert '\\n' not in s and '\\t' not in s
 return 'print('+quote(s)+');\n'
wrap={'kocha':kocha,'yaarlang':yaarlang,'boltlang':lambda s:'emit('+quote(s)+');\n','lim':lim}
rows=[('kocha','Kocha','kocha',('korsat(6*7)','42\n'),('korsat("hi")','hi\n'),'korsat("hi)'),('yaarlang','YaarLang','yaarlang',('shuru karte hai maan lo x = 6 chillao x*7 khatam tata bye bye','42\n'),('shuru karte hai chillao "hi" khatam tata bye bye','hi\n'),'shuru karte hai chillao ( khatam tata bye bye'),('boltlang','Bolt','bolt-lang',('let x = 6; if (x > 1) { emit(x*7); }','42\n'),('emit("hi");','hi\n'),'emit(()'),('lim','LIM','lim',('let a = 6; print(a*7);','42\n'),('print("hi");','hi\n'),'print(()')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsda/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsda-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
