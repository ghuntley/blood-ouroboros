from pathlib import Path
import json
def roderod(s):
 assert s.endswith('\n') and not any(c in s[:-1] for c in ['\n','->','{val}','{loc}'])
 return 'log->'+s
def rplpp(s):
 assert s.endswith('\n')
 t=s[:-1].replace('\\','\\\\')
 for c in ['"','>',' ', '\t','\r','\n']:t=t.replace(c,'\\x%02x'%ord(c))
 return '"'+t+'" .NL\n'
wrap={'roderod':roderod,'rplpp':rplpp}
rows=[('roderod','Roderod','roderod',('set->42\nlog->{val}','42\n'),('loop->2->log->hi','hi\nhi\n'),'loop->-1->log->bad'),('rplpp','RPL++','rpl',('6 7 * .NL','42\n'),('"hi" .NL','hi\n'),'???bad')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsdi/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsdi-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
