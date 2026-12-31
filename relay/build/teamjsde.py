from pathlib import Path
import json,re
def bar(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 text=' & '.join('"'+t+'"' if j%2==0 else "'"+t+"'" for j,t in enumerate(re.split('(")',s[:-1])))
 return 'PROGRAM Relay\nBEGIN\nPRINT '+text+'\nEND\n'
wrap={'bar':bar}
rows=[('bar','bar','bar',('PROGRAM Test\nBEGIN\nPRINT 6*7\nEND\n','42\n'),('PROGRAM Test\nBEGIN\nPRINT "he" & \'"\' & "llo"\nEND\n','he"llo\n'),'PROGRAM Test\nBEGIN\nPRINT "oops\nEND\n')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsde/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsde-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
