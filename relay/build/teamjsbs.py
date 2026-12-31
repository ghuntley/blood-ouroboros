from pathlib import Path
import json
templates={
 'creature':('Creature','creature-lang','import { print } from "habitat.io"\nbegin {\n print(%)\n}\n'),
 'nxl':('NXL','nxl','print(%)\n'),
 'axonlang':('Axon','axon-lang','fn main() -> Unit { print(%) }\n'),
 'mkcode':('MK','mkcode','fn main() { print(%) }\n')}
def guest(t):
 def f(s):
  assert s.endswith('\n')
  return t.replace('%',json.dumps(s[:-1],ensure_ascii=False))
 return f
wrap={n:guest(t) for n,(_,_,t) in templates.items()}
rows=[(n,label,pkg,(t.replace('%','6*7'),'42\n'),(t.replace('%','"hi"'),'hi\n'),t.replace('%','@')) for n,(label,pkg,t) in templates.items()]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsbs/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsbs-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
def axon(s):
 assert s.endswith('\n') and '"""' not in s and not s.endswith('"\n')
 return templates['axonlang'][2].replace('%','"""'+s[:-1]+'"""')
def marker(n,c):
 def encode(s):
  assert s.endswith('\n') and c not in s
  v=json.dumps(s[:-1].replace('\\',c),ensure_ascii=False)
  args=json.dumps(c)+','+json.dumps('\\')
  expr='replace('+v+','+args+')' if n=='nxl' else v+'.replaceAll('+args+')'
  return templates[n][2].replace('%',expr)
 return encode
wrap.update(axonlang=axon,nxl=marker('nxl','&'),mkcode=marker('mkcode','@'))
def nxl_single(s):
 assert s.endswith('\n')
 v=s[:-1]
 expr='{}'
 if chr(96) in v:
  assert 'hh000hh' not in v
  v=v.replace(chr(96),'hh000hh')
  expr="replace({},'hh000hh',from_char_code(96))"
 for char in ('\\','"',"'"):
  mark=next(c for c in '&$GJKQVZq}' if c not in v)
  v=v.replace(char,mark)
  expr="replace("+expr+",'"+mark+"',from_char_code("+str(ord(char))+"))"
 return "print("+expr.replace('{}',"'"+v+"'")+")\n"
wrap['nxl']=nxl_single
