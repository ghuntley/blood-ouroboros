from json import dumps
def lf(s):
 assert s.endswith('\n')
 return s[:-1]
def packed(s):
 s=lf(s)
 terms=[]
 for i,k in enumerate((16384,4096,1024,256,64,16,4)):
  key='~K'+str(i)
  assert key not in s
  if chr(92)*k in s or terms:
   s=s.replace(chr(92)*k,key)
   terms.append((key,4*('~K'+str(i+1) if k>4 else chr(92))))
 x=dumps(s).replace('{','\\{').replace('}','\\}')
 for key,value in terms:x+='.split('+dumps(key)+').join('+dumps(value)+')'
 return 'baa '+x+'\n'
def raw(s,quote):
 assert quote not in s
 return quote+s+quote
wrap={
 'baa':packed,
 'lny':lambda s:'START\nSCHREIB '+dumps(s)+'\n',
 'jawa':lambda s:'tulis '+dumps(lf(s))+'\n',
 'asomiya':lambda s:'kowa('+dumps(lf(s))+')\n',
 'ludwig':lambda s:raw(s,chr(96))+'\n',
 'meet':lambda s:'printLine -> '+raw(lf(s),"'")+';\n',
}
rows=[
 ('baa','Baa','baa-lang','github.com/PatrickJnr/sheep',('baa 6 * 7','42\n'),('baa "xx".split("x").join("ab")','abab\n'),'baa ('),
 ('lny','LNY','lny-interpreter','gitlab.com/pemoprojects/lny2026',('START\nSCHREIB 6 * 7','42'),('START\nSCHREIB "hi"','hi'),'START\nSCHREIB ('),
 ('jawa','Jawalang','jawalang','github.com/Retsudent/Jawalang',('tulis 6*7','42\n'),('tulis (1+2)*2','6\n'),'tulis ('),
 ('asomiya','Asomiya','asomiya','github.com/d43ash1sh/asomiya',('kowa(6*7)','42\n'),('kowa((1+2)*2)','6\n'),'kowa('),
 ('ludwig','Ludwig','ludwig-lang','github.com/ludwig-lang/ludwig-lang',('[* [num `6`] [num `7`]]','42'),('[+ one two]','3'),'[bad]'),
 ('meet','Meet','meet-lang','github.com/Turaiiao/meet-lang',('printLine -> 42;','42\n'),("printLine -> 'hi';",'hi\n'),'printLine -> (;'),
]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsk-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
