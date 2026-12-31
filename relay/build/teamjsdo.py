from pathlib import Path
import json
def quoted(s):
 assert s.endswith('\n')
 return json.dumps(s[:-1],ensure_ascii=False)
def mapl(s):
 return 'leaf text = '+quoted(s).replace(';','\\u003b')+'; print text;\n'
def jitterbit(s):
 return '<trans> WriteToOperationLog('+quoted(s)+') </trans>\n'
wrap={'maplscript':mapl,'jitterbit':jitterbit}
rows=[('maplscript','MAPLScript','maplscript',('seed times x {return x*7}; leaf a = times(6); print a;','42\n'),('leaf s = "hi"; print s;','hi\n'),'print (;'),('jitterbit','Jitterbit Script','jitterbit-script',('<trans> $x=6; WriteToOperationLog($x*7) </trans>','42\n'),('<trans> WriteToOperationLog("hi") </trans>','hi\n'),'<trans> WriteToOperationLog(;) </trans>')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsdo/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsdo-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
