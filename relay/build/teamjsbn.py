from json import dumps
from pathlib import Path
import json
def lf(s):
 assert s.isascii() and s.endswith('\n')
 return s[:-1]
def jojo(s):
 v=''.join(('\\x%02x'%ord(c)) if c in '\'"{}$\\\n\r\t' else c for c in lf(s))
 return "fn put(x) = console.log(x)\nput('"+v+"')\n"
def sava(s):
 assert '"' not in s
 return '<< "'+lf(s)+'"\n'
def egua(s):
 return "escreva('"+lf(s).replace("'",''' ' + "'" + ' '''.strip())+"');\n"
wrap={'cog':lambda s:'note '+dumps(lf(s)).replace('@',r'\@')+'\n','egua':egua,'sava':sava}
rows=[
 ('cog','Cog','cog',('note 6 * 7','42\n'),('note "hi"','hi\n'),'note ('),
 ('egua','Égua','egua',('escreva(6*7);','42\n'),('escreva("hi");','hi\n'),'escreva(;'),
 ('sava','Sava-Lang','sava-lang',('sava n as number\nn = 42\n<< n\n','42\n'),('<< "hi"','hi\n'),'<< *')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsbn/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsbn-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
