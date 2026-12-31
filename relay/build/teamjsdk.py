from pathlib import Path
import json
def quote(s):
 assert s.endswith('\n')
 return json.dumps(s[:-1],ensure_ascii=False)
wrap={'crustvwh':lambda s:'output('+quote(s)+')\n','rtslang':lambda s:'println('+quote(s)+');\n'}
rows=[('crustvwh','Crust (vwh)','crust',('keep a = 6\nif a > 2 { output(a*7) }','42\n'),('output("hi")','hi\n'),'output(()'),('rtslang','RuntypeScript','runtypescript',('const a: number = 6; println(a*7);','42\n'),('println("hi");','hi\n'),'println(()')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsdk/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsdk-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
