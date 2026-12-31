from pathlib import Path
import json
def quoted(s):
 assert s.endswith('\n')
 return json.dumps(s[:-1],ensure_ascii=False)
def phantom(s):
 return 'print('+quoted(s).replace('{','\\{')+')\n'
def sable(s):
 assert s.endswith('\n')
 body=s[:-1]
 decode=''
 check=[]
 def subst(token,value,expr):
  nonlocal body,decode
  if value not in body:return
  assert token not in body
  body=body.replace(value,token)
  decode+=".replace('"+token+"',"+expr+")"
  check.append((token,value))
 for k in [1024,64,8]:
  subst('~B'+str(k)+'~',chr(92)*k,r"'\\'.repeat("+str(k)+")")
 for c,token,lit in [(chr(92),'~SB~',r'\\'),('"','~SQ~',r'\u{22}'),("'",'~SA~',r"\'"),('\n','~SN~',r'\n'),('\t','~ST~',r'\t'),('\r','~SR~',r'\r'),('$','~SD~',r'\$')]:
  subst(token,c,"'"+lit+"'")
 orig=body
 for marker,text in check:orig=orig.replace(marker,text)
 assert orig==s[:-1]
 return "print('"+body+"'"+decode+")\n"
def stlang(s):
 assert s.endswith('\n') and '"' not in s
 return 'print("'+s[:-1]+'")\n'
def chalang(s):
 return 'print('+quoted(s)+');\n'
wrap={'phantom':phantom,'sable':sable,'stlang':stlang,'chalang':chalang}
hi=('print("hi")','hi\n')
rows=[
 ('phantom','Phantom','phantom',('let score: whole = 42\nprint("score {score}")','score 42\n'),hi,'print(()'),
 ('sable','Sable','sable',('fn fib(n) { if n < 2 { return n }; return fib(n - 1) + fib(n - 2) }\nprint(fib(10))','55\n'),hi,'print(()'),
 ('stlang','ST Language','st',('let a = 6\nprint(a*7)','42\n'),hi,'print(()'),
 ('chalang','Cha','cha-lang',('var 茶单 = {龙井: 6, 普洱: 7}; print(茶单.龙井 * 茶单.普洱);','42\n'),('print("hi");','hi\n'),'print(()')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsdp/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsdp-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
