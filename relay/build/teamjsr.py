from json import dumps
def lf(s):
 assert s.endswith('\n')
 return s[:-1]
def hangul(s):
 return '출력('+dumps(lf(s),ensure_ascii=False)+')\n'
def packed(s,lang):
 s=lf(s)
 assert '\n' not in s and '~Rc' not in s
 terms=[]
 for i,k in enumerate((16384,4096,1024,256,64,16,4)):
  key='~R'+str(i)
  assert key not in s
  if chr(92)*k in s or terms:
   s=s.replace(chr(92)*k,key)
   terms.append((key,4*('~R'+str(i+1)) if k>4 else chr(92)*4))
 def lit(t):
  if lang=='niks':return '"'+t.replace('"','~Rc')+'"'
  return '"'+dumps(t,ensure_ascii=False)[1:-1].replace('\\"','\\x22')+'"'
 x=lit(s)
 if lang=='niks':x+='.split("~Rc").join(json.stringify("").charAt(0))'
 for a,b in terms:x+='.split('+lit(a)+').join('+lit(b)+')'
 return 'print('+x+(');\n' if lang=='niks' else ')\n')
wrap={'niks':lambda s:packed(s,'niks'),'ritam':lambda s:packed(s,'ritam'),'hangul':hangul}
rows=[
 ('niks','Niks30','niks30-language','npmjs.com/package/niks30-language',('print(6*7);','42\n'),('print("xx".split("x").join("ab"));','abab\n'),'print(;'),
 ('ritam','Ritam','ritam','github.com/RichardWilliyam/ritam',('print(6*7)','42\n'),('print("xx".split("x").join("ab"))','abab\n'),'print('),
 ('hangul','HangulScript','@uiwwsw/hangulscript','github.com/uiwwsw/hangulscript',('출력(6*7)','42\n'),('출력(잇기(나누기("xx","x"),"ab"))','abab\n'),'출력('),
]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsr-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
