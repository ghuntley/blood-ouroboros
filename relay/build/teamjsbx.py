from pathlib import Path
import json
def quote(s):
 assert s.endswith('\n')
 return json.dumps(s[:-1],ensure_ascii=False)
def cobalt(s):
 return 'out '+quote(s).replace('{',r'\{').replace('}',r'\}')+'\n'
wrap={'clad':lambda s:'say('+quote(s)+')\n','emberjs':lambda s:'print('+quote(s)+')\n','gemloop':lambda s:'"" + '+quote(s)+'\n','cobalt':cobalt}
rows=[
 ('clad','Clad','clad',('say(6*7)','42\n'),('say("hi")','hi\n'),'say('),
 ('emberjs','Ember (Ghostzy0)','emberlang',('fn f(x){ return x*7 }\nprint(f(6))','42\n'),('print("hi")','hi\n'),'print('),
 ('gemloop','GemLoop','gemloop',('6*7','42\n'),('"" + "hi"','hi\n'),'('),
 ('cobalt','Cobalt','cobalt',('out 6*7','42\n'),('out "hi"','hi\n'),'out (')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsbx/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsbx-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
