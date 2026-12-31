from pathlib import Path
import json
def yorlang(s):
 assert s.endswith('\n') and '"' not in s
 return 'sope "'+s[:-1]+'";\n'
def puma(s):
 assert s.endswith('\n') and 'oo000oo' not in s
 assert '@!' not in s
 t=s[:-1].replace('\\','@!').replace('"','oo000oo').replace("'","\\'").replace('\n',r'\n')
 return "show(replace(replace('"+t+"','@!','\\\\'),'oo000oo',substring(JSONStringify(''),0,1)));\n"
def lahlang(s):
 assert s.endswith('\n')
 return 'eh listen lah oi '+json.dumps(s[:-1],ensure_ascii=False)+'; ok lah bye\n'
wrap={'puma':puma,'yorlang':yorlang,'lahlang':lahlang}
rows=[('yorlang','Yorlang','yorlang',('jeki x = 6; sope x*7;','42\n'),('sope "hi";','hi\n'),'sope (;'),('puma','Puma','puma',('func add(a,b) { return a + b; } show(add(35,7));','42\n'),('show("hi");','hi\n'),'show(;'),('lahlang','LahLang','lahlang',('eh listen lah confirm or not (1 same same 1) { oi 6*7; } ok lah bye','42\n'),('eh listen lah oi "hi"; ok lah bye','hi\n'),'eh listen lah oi (; ok lah bye')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjscw/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjscw-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
