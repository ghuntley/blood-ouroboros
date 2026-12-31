from json import dumps
import re
def q(s):return dumps(s,ensure_ascii=False)
def lf(s):
 assert s.endswith('\n')
 return s[:-1]
def verdict(s):
 s=lf(s)
 terms=[]
 for i,k in enumerate((65536,16384,4096,1024,256,64,16,4,1)):
  key='~T'+str(i)
  assert key not in s
  if chr(92)*k in s or terms:
   s=s.replace(chr(92)*k,key)
   terms.append((key,4*('~T'+str(i+1)) if k>1 else chr(92)))
 x=q(s).replace('{','\\{').replace('}','\\}')
 for a,b in terms:x='join(split('+x+','+q(a)+'),'+q(b)+')'
 return 'print('+x+')\n'
def fiss(s):
 assert '"' not in s and not re.search(r'\{\w+\}',s)
 return 'out = "'+s+'"\ncall print\n'
wrap=dict(verdict=verdict,kwe=lambda s:'bipụta('+q(lf(s))+')\n',yoyo=lambda s:'yo yo\nbol '+q(lf(s))+'\nbye scene\n',fiss=fiss)
rows=[
 ('verdict','Verdict','@quaedra/verdict','github.com/quaedra/verdict',('print(6*7)','42\n'),('print(join(split("xx","x"),"ab"))','abab\n'),'print('),
 ('kwe','Kwechiri','kwechiri','github.com/Jmmadubuike/kwechiri-programming-language',('bipụta(6*7)','42\n'),('bipụta(2+5)','7\n'),'bipụta('),
 ('yoyo','YOYO','yoyo-lang','npmjs.com/package/yoyo-lang',('yo yo\nbol 6*7\nbye scene','42\n'),('yo yo\nbol "a"+"b"\nbye scene','ab\n'),'yo yo\nbol (\nbye scene'),
 ('fiss','Fissting','fissting-lang','github.com/vladimka/fissting-lang',('out = 6*7\ncall print','42'),('out = "a"+"b"\ncall print','ab'),'out = (\ncall print'),
]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjst-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)

# A single-quoted HydroScript literal allows a raw Fissting program to produce it.
import teamjss
def hydro_single(s):
 x=teamjss.hydro(s)
 def single(m):
  body=m[0][1:-1].replace("'",r"\x27").replace(r'\"',r'\x22').replace("{",r"\x7b")
  return "'"+body+"'"
 return re.sub(r'"(?:[^"\\]|\\.)*"',single,x)
