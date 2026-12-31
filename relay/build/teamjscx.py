from pathlib import Path
import json
def kaleshscript(s):
 assert '"' not in s
 return 'bhauk "'+s+'" nikal lawde\n'
def chronoloom(s):
 assert s.endswith('\n')
 t=s[:-1].replace('\\','\\\\').replace("'","\\'").replace('"',"'+char(34)+'").replace('\n',r'\n')
 return "print('"+t+"')\n"
def companionflow(s):
 assert s.endswith('\n')
 return 'print('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'kaleshscript':kaleshscript,'chronoloom':chronoloom,'companionflow':companionflow}
rows=[('kaleshscript','KaleshScript','kaleshscript',('chutiye ye a hai 6 chutiye ye b hai a * 7 bsdk agar b > 0 kar: bhauk b nikal lawde','42'),('bhauk "hi" nikal lawde','hi'),'bhauk "hi"'),('chronoloom','Chronoloom','chronoloom',('fn fib(n){ if n < 2 { return n } return fib(n-1)+fib(n-2) } print(fib(10))','55\n'),('print("hi")','hi\n'),'print(()'),('companionflow','Companion Flow','companion-flow',('signal total = 0 event add(n) on add(n) { total = total + n print(total) } emit add(42)','42\n'),('print("hi")','hi\n'),'print(()')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjscx/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjscx-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
