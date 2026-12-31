from pathlib import Path
import json
def q(s):
 assert s.endswith('\n')
 return json.dumps(s[:-1],ensure_ascii=False)
def helium(s):
 assert s.endswith('\n') and chr(92)+chr(96) not in s
 return "print("+(" + '"+chr(96)+"' + ").join(chr(96)+x+chr(96) for x in s[:-1].split(chr(96)))+")\n"
wrap={'engcode':lambda s:'say '+q(s)+'\n','luxbin':lambda s:'print('+q(s)+')\n','heliumlarvance':helium}
rows=[('engcode','EngCode','engcode',('set x to 6\nsay x times 7','42\n'),('say "hi"','hi\n'),'say ('),('luxbin','LUXBIN Light Language','luxbin-lang',('let x = 6\nprint(x*7)','42\n'),('print("hi")','hi\n'),'print(()'),('heliumlarvance','Helium (Larvance)','helium',('a = 6\nprint(str(a*7))\n','42\n'),('print("hi")','hi\n'),'print(()')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsdc/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsdc-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
