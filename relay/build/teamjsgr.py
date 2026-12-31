import json
from pathlib import Path
def primitivepl(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and '"' not in s
 return 'printLine("'+s[:-1]+'")\n'
def eaglescript(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 body=s[:-1].replace('\\','\\\\').replace('"','\\x22').replace("'","\\x27").replace('#','\\x23').replace('$','\\x24')
 return "konstante data='"+body+"';shfaq(data);\n"
wrap={'primitivepl':primitivepl}
rows=[('primitivepl','Primitive Programming Language','ppl-lang',('printLine(6*7)','42\n'),('printLine(3 + 5 * 4)','23\n'),'printLine(bad)')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsgr/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsgr-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
