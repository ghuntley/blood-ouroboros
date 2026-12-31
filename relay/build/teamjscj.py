from pathlib import Path
import json
def rexlang(s):
 assert s.endswith('\n') and not any(c in s[:-1] for c in ('\n','#','{','}','//'))
 return 'p '+s
def brolang(s):
 assert s.endswith('\n') and '//' not in s and '"' not in s
 return 'say "'+s[:-1]+'"\n'
wrap={'rexlang':rexlang,'wqbro':brolang}
rows=[('rexlang','Rex','rex-language',('p {6*7}','42\n'),('p hi','hi\n'),'if ('),('wqbro','BroLang (wqrzdn)','brolang_public',('lock x = 6; say x*7','42\n'),('say "hi"','hi\n'),'say %')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjscj/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjscj-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
