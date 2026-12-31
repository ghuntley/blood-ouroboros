import json
from pathlib import Path
def koideno(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and '"' not in s and "'" not in s
 return 'print("'+s[:-1]+'");  \n'
def mommyscript(s):
 target=getattr(s,'target',None)
 if target is None:
  assert s.endswith('\n')
  data=s[:-1]
  suffix=''
 else:
  assert target.endswith('\n')
  data=target
  suffix=r'.replace(/[\s\S]/g,c=>c.charCodeAt(0)+`&#`)'
 text=json.dumps(data)[1:-1].replace('\\"','\\x22').replace("'","\\x27").replace('`','\\x60').replace('$','\\x24')
 return 'remember darling data: sweetheart = `'+text+'`'+suffix+';whisper(data);\n'
wrap={'koideno':koideno}
rows=[('koideno','Koi','koideno',('class Six { _mul(n){ return n * 6; } } print(Six() * 7);','42\n'),('var x=11;print(x+1);','12\n'),'print(;')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjshb/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjshb-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)

def mommy_gocat(s):
 # Keep goCAT's prefix and suffix inside Koi-compatible template literals.
 return mommyscript(s).replace('whisper(data);',r'whisper(`catsays: \x22`+data+`\x22`);')
