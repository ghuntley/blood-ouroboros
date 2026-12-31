import json
from pathlib import Path
def quicktypepl(s):
 assert s.endswith('  \n') and "'" not in s and '\n' not in s[:-1]
 return "log('"+s[:-3]+"')\n"
def mommyscript(s):
 if hasattr(s,'target'):
  # Garrote needs the run-time table encoded in decimal, as in teamrustnx.
  assert s.target.endswith('\n')
  data=json.dumps(s.target).replace("'","\\x27")
  return 'remember darling data: sweetheart = '+data+r'.replace(/[\s\S]/g,c=>c.charCodeAt(0)+"&#");whisper(data);  '+'\n'
 assert s.endswith('\n')
 return 'remember darling data: sweetheart = '+json.dumps(s[:-1],ensure_ascii=False).replace("'","\\x27")+';whisper(data);  \n'
wrap={'quicktypepl':quicktypepl}
rows=[('quicktypepl','Quick Type','quicktypels',('log(6+7)','13  \n'),('log("hello")','hello  \n'),'log(missing)')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsgs/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsgs-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
