from pathlib import Path
import json
def lea(s):
 assert s.endswith('\n') and not any(x in s for x in ('dd000dd',chr(96),'{'))
 return 'print(replace('+chr(96)+s[:-1].replace('\\','dd000dd')+chr(96)+','+chr(96)+'dd000dd'+chr(96)+',charAt(toJson('+chr(96)+'"'+chr(96)+'),1)))\n'
def luxary(s):
 assert s.endswith('\n') and '\\' not in s and '\n' not in s[:-1]
 return 'print('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'lea':lea,'luxary':luxary}
rows=[('lea','Lea','lea',('[6,7] /> sum /> print','13\n'),('print("hi")','hi\n'),'print(()'),('luxary','Luxary','luxary',('var x = 6 print(x*7)','42\n'),('print("hi")','hi\n'),'print(()')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsdb/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsdb-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
