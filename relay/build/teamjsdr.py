from pathlib import Path
import json
def quoted(s):
 assert s.endswith('\n')
 return json.dumps(s[:-1],ensure_ascii=False)
def noolang(s):return 'print '+quoted(s)+'\n'
def clats(s):return 'echo('+quoted(s)+')\n'
wrap={'noolang':noolang,'clats':clats}
rows=[
 ('noolang','Noolang','noolang',('double = fn x => x * 2; print (show (double 21))','42\n'),('print "hi"','hi\n'),'print(()'),
 ('clats','Custom Language Abomination','custom-language-abomination',('var x = 6; echo(x*7);','42\n'),('echo("hi")','hi\n'),'echo(()')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsdr/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsdr-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
