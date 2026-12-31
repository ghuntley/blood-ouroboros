from pathlib import Path
import json,re
def kannadascript(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 pieces=[("'" + part + "'" if part=='"' else '"'+part+'"') for part in re.split('(")',s[:-1]) if part]
 return 'namaskara helu '+(' + '.join(pieces) if pieces else '""')+'; matte sigona\n'
def mel(s):
 assert s.endswith('\n') and '\r' not in s
 return '⋔∫‖('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'kannadascript':kannadascript,'mel':mel}
rows=[
 ('mel','MEL','mel',('craft twice(n) { drop n * 2 } say(twice(21))','42\n'),('⋔∫‖("hi")','hi\n'),'say(()'),
 ('kannadascript','KannadaScript','kannadascript.ks',('namaskara idu m = {"6":42}; helu m[6]; matte sigona','42\n'),('namaskara karya add(a,b) { vapasu a+b; } helu add(11,22); matte sigona','33\n'),'namaskara helu (; matte sigona')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsdv/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsdv-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
