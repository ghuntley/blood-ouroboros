from pathlib import Path
import json
def quoted(s):
 assert s.endswith('\n')
 return json.dumps(s[:-1],ensure_ascii=False)
def nih(s):
 return 'cpu fn main()->void{print('+quoted(s)+');}\n'
def oglang(s):
 # OgLang lexes the string, then emits the contents in a JavaScript literal.
 # Escape both delimiters as hex so surrounding programs see no double quote.
 assert s.endswith('\n')
 body=quoted(s)[1:-1].replace(r'\"',r'\x22').replace("'",r'\x27')
 return "fn main()->void{print('"+body.replace(chr(92),chr(92)*2)+"');}\n"
wrap={'nih':nih,'oglang':oglang}
rows=[
 ('nih','NIH','nih-lang',('fn gain[G:f32](x:f32)->f32{x*G} cpu fn main()->void{print(gain[6.0](7.0));}','42\n'),('cpu fn main()->void{print("hi");}','hi\n'),'fn nope(x:f32)->f32{print(x);x} cpu fn main()->void{print(nope(1.0));}'),
 ('oglang','OgLang','og-lang',('fn main()->void{let a: number = 6; print(a*7);}','42\n'),('fn main()->void{print("hi");}','hi\n'),'fn main()->void{print(()}')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsdt/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsdt-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
