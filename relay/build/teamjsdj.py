from pathlib import Path
import json
def tesl(s):
 assert s.endswith('\n') and '"' not in s
 return '(print "'+s[:-1]+'")\n'
def eslang(s):
 assert s.endswith('\n')
 t=json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace('\\"','\\u0022').replace("'",'\\u0027')
 return "print '"+t+"';\n"
wrap={'tesl':tesl,'eslang':eslang}
rows=[('tesl','Tesl','tesl',('(print (([x:number y:number]:number y) 7 42))','42\n'),('(print "hi")','hi\n'),'(print (([x:number]:number x) "hi"))'),('eslang','Espresso Script Language','eslang',('(print (6 * 7))','42\n'),('print "hi";','hi\n'),'(print (')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsdj/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsdj-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
