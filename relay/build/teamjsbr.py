from pathlib import Path
import json,re
def fart(s):
 assert s.endswith('\n') and '"' not in s
 return 'fart main() { smell("'+s[:-1]+'"); }\n'
def terml(s):
 assert all(ord(c)<65536 for c in s)
 special={'"':'d',"'":'q','\n':'l','\\n':'b'}
 code=["NEW_LST '"+name+"'\nPUSH "+name+" "+str(ord(c[0])) for c,name in special.items()]
 for t in re.split(r"""(["'\n]|\\n)""",s):
  if t:code.append('OUT '+special.get(t,"'"+t+"'"))
  if t=='\\n':code.append("OUT 'n'")
 return '\n'.join(code)+'\n'
def typestack(s):
 assert s.endswith('\n')
 return json.dumps(s[:-1],ensure_ascii=False)+' print drop\n'
wrap={'fart':fart,'terml':terml,'typestack':typestack}
rows=[
 ('fart','Fart','fart',('fart main() { smell(6*7); }','42\n'),('fart main() { smell("hi"); }','hi\n'),'fart main('),
 ('terml','Terml','terml',("NEW 'x' 6\nMUL x 7\nOUT x\n",'42'),("OUT 'hi'",'hi'),'badop'),
 ('typestack','TypeStack','typestack',('6 7 * print drop','42\n'),('"hi" print drop','hi\n'),'nonsense')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsbr/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsbr-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
