from pathlib import Path
import json
def emit(t):
 def f(s):
  assert s.endswith('\n')
  return t.replace('%',json.dumps(s[:-1],ensure_ascii=False))+'\n'
 return f
def ablang(s):
 assert '"' not in s and s.endswith('\n')
 return 'print "'+s[:-1]+'"\n'
templates={
 'agila':('Agila','agila-language-','sabihin(%)'),
 'melloku':('Melloku','melloku','fn main():int { print(%); return 0; }'),
 'zeelang':('Zee','zee-lang','fn main() { println(%) }'),
 'ablang':('ABLang','ablang-interpreter','print %')}
wrap={n:emit(t) for n,(_,_,t) in templates.items()}
wrap['ablang']=ablang
rows=[(n,label,pkg,(t.replace('%','6*7'),'42\n'),(t.replace('%','"hi"'),'hi\n'),t.replace('%','(')) for n,(label,pkg,t) in templates.items()]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsbw/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsbw-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
