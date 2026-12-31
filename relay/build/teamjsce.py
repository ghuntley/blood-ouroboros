from pathlib import Path
import json
def q(s):
 assert s.endswith('\n')
 return json.dumps(s[:-1],ensure_ascii=False)
wrap={'furryscript':lambda s:'purr('+q(s)+')\n','kyroscript':lambda s:'print('+q(s)+')\n','moedertaal':lambda s:'say '+q(s)+'\n'}
rows=[
 ('furryscript','FurryScript','furryscript',('meow x = 6\npurr(x*7)','42\n'),('purr("hi")','hi\n'),'purr(()'),
 ('kyroscript','KyroScript','kyroscript',('print(6*7)','42\n'),('print("hi")','hi\n'),'print(()'),
 ('moedertaal','Moedertaal','moedertaal',('say 6*7','42\n'),('say "hi"','hi\n'),'say (')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsce/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsce-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
