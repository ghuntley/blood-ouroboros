from pathlib import Path
import json
def lythra(s):
 assert s.endswith('\n')
 return 'log '+json.dumps(s[:-1],ensure_ascii=False).replace('{',r'\{').replace('}',r'\}')+'\n'
def clou(s):
 assert s.endswith('\n') and "\\'" not in s
 return "print("+""" + "'" + """.join("'"+v+"'" for v in s[:-1].split("'"))+");\n"
wrap={'clou':clou,'lythra':lythra}
rows=[('clou','Clou','cloulang',('let x = [6]; if (len(x) == 1) { print(x[0]*7); }','42\n'),('print("hi");','hi\n'),'print(()'),('lythra','Lythra','lythra',('let x = 6*7\nlog "{x}"','42\n'),('log "hi"','hi\n'),'log (')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsct/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsct-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
