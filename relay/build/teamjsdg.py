from pathlib import Path
import json
def stckjr(s):
 assert s.endswith('\n') and chr(92) not in s
 return '"'+s[:-1].replace('"',chr(92)+'"')+'">o\n'
wrap={'stckjr':stckjr}
rows=[('stckjr','Stck (Runzer)','stck',('6>a a*7 a>o','42\n'),('"hi">o','hi\n'),'bad!')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsdg/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsdg-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
