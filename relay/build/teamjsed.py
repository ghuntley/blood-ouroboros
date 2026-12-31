import json
from pathlib import Path
def maduralang(s):
 assert s.endswith('\n') and '\r' not in s
 def single(t):
  return "'"+t.replace('\\','\\\\').replace("'","\\'").replace('\n','\\n').replace('\t','\\t')+"'"
 parts=[single(t) for t in s[:-1].split('"')]
 return 'kocaaghi('+'+String.fromCharCode(34)+'.join(parts)+');\n'
wrap={'maduralang':maduralang}
rows=[('maduralang','MaduraLang','maduralang',('lakona twice(n) { pabali n * 2; } kocaaghi(twice(21));','42\n'),("bhangsa Buku { nyiptaaghi(n) { dibi'.n = n; } page() { pabali dibi'.n; } } sango b = anyar Buku(13); kocaaghi(b.page());",'13\n'),'kocaaghi("bad')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsed/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsed-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
