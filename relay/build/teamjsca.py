from pathlib import Path
import json
def quote(s):
 assert s.endswith('\n')
 return json.dumps(s[:-1],ensure_ascii=False)
def wuttyi(s):
 assert s.endswith('\n') and '"' not in s
 return '(print "'+s[:-1]+'")\n'
wrap={'apcsp':lambda s:'DISPLAY('+quote(s)+')\n','sammy':lambda s:'console.log('+quote(s)+')\n','dylang':lambda s:'string x = '+quote(s)+'\nconsole.log(x)\n','wuttyi':wuttyi}
rows=[
 ('apcsp','AP CSP pseudocode','collegeboard-interpreter',('DISPLAY(6*7)','42\n'),('DISPLAY("hi")','hi\n'),'DISPLAY('),
 ('sammy','Sammy','sammy-lang',('function f(x){x * 7}\nconsole.log(f(6))','42\n'),('console.log("hi")','hi\n'),'console.log('),
 ('dylang','DyLang','dylang',('int a = 6 * 7\nconsole.log(a)','42\n'),('string x = "hi"\nconsole.log(x)','hi\n'),'int x = "x"'),
 ('wuttyi','Wuttyi','wuttyi-lang',('(print (* 6 7))','42\n'),('(print "hi")','hi\n'),'(print (')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsca/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsca-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
def sammy(s):
 assert s.endswith('\n')
 v=''.join('\\x%02x'%ord(c) if c in '\\"#$\x60{}' or ord(c)<32 else c for c in s[:-1])
 return 'console.log("'+v+'")\n'
wrap['sammy']=sammy
