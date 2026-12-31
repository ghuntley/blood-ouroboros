from pathlib import Path
import json
def q(s):
 assert s.endswith('\n')
 return json.dumps(s[:-1],ensure_ascii=False)
wrap={'nyanco':lambda s:'main = '+q(s)+'; print\n','diwa':lambda s:'ipakita '+q(s)+'\n'}
rows=[('nyanco','Nyanco','nyanco',('main = 6 * 7; print','42\n'),('main = "hi"; print','hi\n'),'main = ('),('diwa','Diwa','diwa',('ipakita 6*7','42\n'),('ipakita "hi"','hi\n'),'ipakita (')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjscm/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjscm-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
