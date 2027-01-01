import json,re
from pathlib import Path
def scopescript(s):
 assert s.endswith(' \n') and '\r' not in s and '\n' not in s[:-2]
 pieces=[('"'+t+'"' if t=="'" else "'"+t+"'") for t in re.split("(')",s[:-2]) if t]
 stmts=[]
 vid=0
 cur=pieces
 while len(cur)>25:
  nxt=[]
  for i in range(0,len(cur),25):
   chunk=cur[i:i+25]
   if len(chunk)==1:nxt.append(chunk[0])
   else:
    vname=f'_v{vid}'
    vid+=1
    stmts.append(f'{vname}='+'+'.join(chunk)+';')
    nxt.append(vname)
  cur=nxt
 return ''.join(stmts)+"print("+"+".join(cur)+");\n"
wrap={'scopescript':scopescript}
rows=[('scopescript','ScopeScript','scopescript',('print(6*7);','42 \n'),('foo = () => { message = "Hello"; return message; }; print(foo());','Hello \n'),'print("bad;')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsec/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsec-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
