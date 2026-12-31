from pathlib import Path
import json
def vow(s):
 assert s.endswith('\n')
 return 'print('+chr(96)+s[:-1].replace(chr(96),'` + "`" + `')+chr(96)+')\n'
def lunar(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 return "println('"+s[:-1].replace('\\','\\\\').replace("'","\\'")+"')\n"
wrap={'vow':vow,'lunarlang':lunar}
rows=[('vow','Vow','vow',('let a = [6, 7]\nprint(a[0] * a[1])','42\n'),('print("hi")','hi\n'),'print(()'),('lunarlang','Lunar','lunar',('6 * 7 |> println','42\n'),('println("hi")','hi\n'),'println(()')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsdl/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsdl-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
