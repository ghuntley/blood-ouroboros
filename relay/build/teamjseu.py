import json
from pathlib import Path
def myth(s):
 assert s.endswith('\n') and '\r' not in s
 text=s[:-1]
 rules={}
 for length in (1024,128,16,1):
  key='~B'+str(length)+'Z'
  assert key not in text
  value='\\'*length
  if value in text:
   text=text.replace(value,key)
   rules[key]=value
 assert rules
 return json.dumps({'_':text,**rules},separators=(',',':'),ensure_ascii=False)+'\n'
wrap={'myth':myth}
rows=[('myth','Myth','myth-lang',('{"a":"Hello","b":"World","_":"a b!"}','Hello World!\n'),('{"_":"bbabaa","ba":"ab"}','aaabbb\n'),'{"_":')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjseu/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjseu-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
