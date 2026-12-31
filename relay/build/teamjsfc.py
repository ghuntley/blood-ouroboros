import json
from pathlib import Path
def honeyscript(s):
 assert s.endswith('\n') and "'" not in s
 import teamjsac
 src=teamjsac.Program("print('"+s[:-1]+"')\n")
 src.target=s.target
 return src
def hydro(item):
 import teamjsac
 a=teamjsac.hydro(item)
 assert a.endswith("}')\n")
 q=chr(92)+'x22';z=chr(92)+'x27'
 return a.replace("console.log('","console.log('print "+q+'print('+z)[:-3]+z+')'+q+";')\n"
wrap={'honeyscript':honeyscript}
rows=[('honeyscript','Honeyscript','honeyscript',('let x = 6; print(x*7)','42\n'),("print('Hi')",'Hi\n'),"print('bad")]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsfc/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsfc-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
