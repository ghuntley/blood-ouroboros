from json import dumps
def q(s):return dumps(s,ensure_ascii=False)
def lf(s):
 assert s.endswith('\n')
 return s[:-1]
def packed(s,lang):
 terms=[]
 for i,k in enumerate((65536,16384,4096,1024,256,64,16,4,1)):
  key='~P'+str(i)
  assert key not in s
  if chr(92)*k in s or terms:
   s=s.replace(chr(92)*k,key)
   terms.append((key,4*('~P'+str(i+1)) if k>1 else chr(92)))
 x=q(s)
 for a,b in terms:
  if lang=='bare':x='stringReplace('+x+','+q(a)+','+q(b)+')'
  else:x+=' | split('+q(a)+') | join('+q(b)+')'
 return x
wrap={
 'bare':lambda s:'return '+packed(s,'bare')+'\n',
 'qlang':lambda s:packed(s,'qlang')+'\n',
 'novi':lambda s:'say '+q(lf(s))+';\n',
 'candor':lambda s:'say '+q(lf(s))+'\n',
 'nocap':lambda s:'yo chat\nflex '+q(lf(s))+';\naight, touch grass\n',
}
rows=[
 ('bare','BareScript','bare-script','github.com/craigahobbs/bare-script',('return 6*7','42'),('return stringReplace("xx","x","ab")','abab'),'return ('),
 ('qlang','Qlang','@kaluchi/qlang','github.com/kaluchi/qlang',('6 | mul(7)','42'),('"xx" | split("x") | join("ab")','abab'),'('),
 ('novi','Novi','novi-language','github.com/GlydexStudio/Novi-Programming-Language',('say 6 * 7;','42\n'),('say "hi";','hi\n'),'say (;'),
 ('candor','Candor','candor-lang','github.com/kirpajeet12/candor-lang',('say 6 * 7','42\n'),('say "hi"','hi\n'),'say ('),
 ('nocap','NoCap','nocap-lang','npmjs.com/package/nocap-lang',('yo chat\nflex 6*7;\naight, touch grass','42\n'),('yo chat\nflex "hi";\naight, touch grass','hi\n'),'yo chat\nflex (;\naight, touch grass'),
]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsp-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
