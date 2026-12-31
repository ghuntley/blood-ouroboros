from pathlib import Path
import json
def blockscript(s):
 assert s.endswith('\n')
 return json.dumps(['while','k',1,[['set','v',s[:-1]],['log','v'],['set','k',1]]],ensure_ascii=False,separators=(',',':'))+'\n'
def tavi(s):
 assert s.endswith('\n')
 return 'show '+json.dumps(s[:-1],ensure_ascii=False)+'\n'
def bolguru(s):
 assert s.endswith('\n') and '\\' not in s
 return 'class shuru likho '+json.dumps(s[:-1],ensure_ascii=False)+'; chhutti\n'
wrap={'blockscript':blockscript,'bolguru':bolguru,'tavi':tavi}
rows=[('blockscript','BlockScript','blockscript',('["while","k",1,[["set","v",6],["set","n",7],["*","v","n"],["log","v"],["set","k",1]]]','42\n'),(blockscript('hi\n'),'hi\n'),'["while"'),('bolguru','Bol Guru','bol-guru',('class shuru likho 6*7; chhutti','42\n'),('class shuru likho "hi"; chhutti','hi\n'),'likho ('),('tavi','Tavi','tavi',('show 6*7','42\n'),('show "hi"','hi\n'),'show (')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjscl/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjscl-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
