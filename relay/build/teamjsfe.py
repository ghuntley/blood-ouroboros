import json
from pathlib import Path
import teamjsac
def assemble(text):
 assert chr(92) not in text
 return 'Std::Io::println('+(','+chr(34)+chr(39)+chr(34)+',').join("'"+part+"'" for part in text.split("'"))+')'
def noktoy(s):
 assert s.endswith('\n')
 src=teamjsac.Program(assemble(s[:-1])+'\n')
 src.target=s.target
 return src
def hydro(item):
 a=teamjsac.hydro(item)
 assert a.endswith("}')\n")
 pattern=assemble('print "print(\'@\')";').replace('"',r'\x22').replace("'",r'\x27')
 prefix,suffix=pattern.split('@')
 return a.replace("console.log('","console.log('"+prefix)[:-3]+suffix+"')\n"
wrap={'noktoy':noktoy}
rows=[('noktoy','Noktoy','noktoy',('Std::Io::println(6*7)','42\n'),('Std::Io::println("abc",5)','abc5\n'),'Std::Io::println(6*7;')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsfe/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsfe-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=60)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
