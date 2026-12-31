from pathlib import Path
import json
def quoted(s):
 assert s.endswith('\n')
 return json.dumps(s[:-1],ensure_ascii=False)
def oakland(s):return 'System.out.println('+quoted(s)+');\n'
def jenna(s):return 'let result = '+quoted(s)+' |> print\n'
def chettalang(s):
 assert s.endswith('\n')
 return "para('"+s[:-1].replace(chr(92),chr(92)*2).replace("'",r"\'")+"')\n"
def dabome(s):return 'print('+quoted(s)+')\n'
wrap={'jenna':jenna,'oakland':oakland,'chettalang':chettalang,'dabome':dabome}
rows=[
 ('jenna','Jenna','jenna',('let result = 6 * 7 |> intToString |> print','42\n'),('let result = "hi" |> print','hi\n'),'let result = "hi" |> 42'),
 ('oakland','OakLand','oakland-compiler',('int x = 6; System.out.println(x * 7);','42\n'),('System.out.println("hi");','hi\n'),'System.out.println(;)'),
 ('chettalang','ChettaLang','chettalang',('sookshikku age = 6\npara(age*7)','42\n'),('para("hi")','hi\n'),'para(()'),
 ('dabome','Dabome','dabome',('fn saberi(a,b) { a + b } print(saberi(20,22))','42\n'),('print("hi")','hi\n'),'print(()')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsdq/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsdq-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
