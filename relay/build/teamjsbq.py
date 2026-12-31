from pathlib import Path
import json
def q(s):
 assert s.endswith('\n') and '"' not in s
 return '"'+s[:-1]+'"'
def quill(s):
 assert s.endswith('\n')
 return "print('"+json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace("'",r"\'").replace(r'\"',r'\u{22}')+"');\n"
wrap={'plumscript':lambda s:'print('+q(s)+')\n','quillts':quill}
rows=[
 ('plumscript','PlumScript','plumscript',('print(6*7)\n','42\n'),('print("hi")\n','hi\n'),'print(\n'),
 ('quillts','Quill (Tendo505)','quill',('print([6, 36] |> sum);','42\n'),('print("hi");','hi\n'),'print(@);')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsbq/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsbq-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
