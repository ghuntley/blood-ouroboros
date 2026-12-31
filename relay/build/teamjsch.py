from pathlib import Path
import json
def santai(s):
 assert s.endswith('\n')
 v=''.join('\\x%02x'%ord(c) if c in "\\'\"" or ord(c) in (96,36,123,125) or ord(c)<32 else c for c in s[:-1])
 return "spil('"+v+"')\n"
def satisscript(s):
 assert '"' not in s and s.endswith('\n')
 return 'print("'+s[:-1]+'");\n'
wrap={'satisscript':satisscript,'santai':santai}
rows=[('satisscript','SatisScript','satisscript',('print(6*7);','42\n'),('print("hi");','hi\n'),'print('),('santai','Santai','santai',('spil(6*7)','42\n'),('spil("hi")','hi\n'),'spil(')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsch/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsch-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
