from json import dumps
def lf(s):
 assert s.endswith('\n')
 return s[:-1]
def indori(s):
 x=dumps(lf(s),ensure_ascii=False)[1:-1].replace(chr(92)+'"',chr(92)+'u0022').replace("'","\\u0027").replace(chr(92),chr(92)*2)
 return "bhiya_bol('"+x+"');\n"
def ludolf(s):
 return "+\"'\"+".join("'"+x+"'" for x in s.split("'"))+'\n'
def quo(s):
 assert '"' not in s
 return ''.join('(print "'+x+'")\n' for x in lf(s).split('\n'))
wrap={'ludolf':ludolf,'quo':quo,'indori':indori,'odia':lambda s:'dekha '+dumps(lf(s),ensure_ascii=False)+'\n','setanta':lambda s:'scriobh('+dumps(lf(s),ensure_ascii=False)+')\n'}
rows=[
 ('odia','Odialang','@devsuvam/odialang',('dekha 6 * 7','42\n'),('dhara x = "abc"\ndekha x+"!"','abc!\n'),'dekha "'),
 ('indori','IndoriLang','@indori-lang/compiler',('kaam x laa_re 10; bhiya_bol(x);','10\n'),('bhiya_bol(6*7);','42\n'),'kaam x laa_re ;'),
 ('setanta','Setanta','setanta',('scriobh(6*7)','42\n'),('x := "a"\nscriobh(x+"b")','ab\n'),'scriobh('),
 ('ludolf','LudolfC','ludolfc',('6*7','42'),('x:="hi"\nx+"!"','hi!'),'(1 +'),
 ('quo','Quo','@kelsny/quo',('(print "abc")','abc\n'),('(print (+ 1 2))','3\n'),'(')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsaz-'+n+'.js'],[a,b],'npmjs.com/package/'+pkg)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
