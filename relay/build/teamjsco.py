from pathlib import Path
import json
def q(s):
 assert s.endswith('\n')
 return json.dumps(s[:-1],ensure_ascii=False)
wrap={'forge':lambda s:'print('+q(s)+');\n','pseudocodigo':lambda s:'INICIO ESCREVA('+q(s)+'); FIMALGORITMO\n'}
rows=[('forge','Forge','forge-compiler',('let x=6; print(x*7);','42\n'),('print("hi");','hi\n'),'print(()'),('pseudocodigo','Pseudocódigo','pseudocodigo',('INICIO ESCREVA(6*7); FIMALGORITMO','42\n'),('INICIO ESCREVA("hi"); FIMALGORITMO','hi\n'),'INICIO ESCREVA((); FIMALGORITMO')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsco/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsco-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
