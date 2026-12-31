import json,html
from pathlib import Path
def htpl(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and '{{' not in s
 x=html.escape(s[:-1],quote=True).replace('\\','&#92;')
 return "<htpl><output message='"+x+"'/></htpl>\n"
wrap={'htpl':htpl}
rows=[('htpl','HTPL','htpl',('<htpl><output message="{{6*7}}"/></htpl>','42\n'),('<htpl><set name="x" value="11"/><output message="{{x+1}}"/></htpl>','12\n'),'<htpl><call name="bad"/></htpl>')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsgv/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsgv-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
