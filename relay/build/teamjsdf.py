from pathlib import Path
import json
def q(s):
 assert s.endswith('\n')
 return json.dumps(s[:-1],ensure_ascii=False)
wrap={'limx':lambda s:'println('+q(s)+')\n','pearlang':lambda s:'print('+q(s)+');\n'}
rows=[('limx','LIM (SlayyedGuy)','lim-lang',('let x = 6; println(strcon("value=", x*7))','value=42\n'),('println("hi")','hi\n'),'println(()'),('pearlang','PearLang','pearlang',('define num x = 6; print(x*7);','42\n'),('print("hi");','hi\n'),'print(()')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsdf/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsdf-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
