from pathlib import Path
import json
def craftlang(s):
 assert s.endswith('\n') and 'Q0Q0Q' not in s
 v=s[:-1].replace('\\','\\\\').replace("'","\\'").replace('"','Q0Q0Q').replace('\n',r'\n')
 return "println('"+v+"'.replace('Q0Q0Q',fromCodePoint(34)))\n"
def mian(s):
 assert '"' not in s and s.endswith('\n')
 return 'print "'+s[:-1]+'";\n'
def bekascript(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 return 'nongol '+json.dumps(s[:-1],ensure_ascii=False)+';\n'
wrap={'mian':mian,'bekascript':bekascript,'craftlang':craftlang}
rows=[('mian','Mian','mian-language',('fun fib(n) { done n < 2 { return n; } return fib(n-1) + fib(n-2); }\nprint fib(10);','55\n'),('print "hi";','hi\n'),'print (;'),('bekascript','BekaScript','bekascript',('punya x = 6; kalo (x < 7) { nongol x*7; }','42\n'),('nongol "hi";','hi\n'),'foo'),('craftlang','CraftLang','craftlang',('fn fib(n) { if n <= 1 { return n } return fib(n - 1) + fib(n - 2) }\nprintln(fib(10))','55\n'),('println("hi")','hi\n'),'println(()')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjscs/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjscs-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
