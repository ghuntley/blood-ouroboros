def ampl(s):
 body=s.replace('\\','\\\\').replace("'","''").replace('\n','\\n').replace('\t','\\t').replace('\r','\\r')
 return "param msg symbolic := '"+body+"'; printf '%s', msg;\n"
def fishshell(s):
 assert s.endswith('\n')
 return "set msg '"+s[:-1].replace('\\','\\\\').replace("'","\\'")+"'\nstring join '' $msg\n"
wrap={'ampl':ampl,'fishshell':fishshell}
labels={'ampl':['AMPL','Scalar parameters and indexed output / Python WASI'],'fishshell':['Friendly interactive shell','Fish builtins, lists and loops / Python WASI']}
cases={
'ampl':[('param n := 6; let n := n+1; print 6*n;','42\n'),('set I := 2..4; printf {i in I}: "%d ", i^2;','4 9 16 '),("param x symbolic := 'A'; print x & 'B';",'AB\n')],
'fishshell':[('set x red green blue; string join / $x; echo $x[-1]','red/green/blue\nblue\n'),('set n x y; set -a n z; for k in $n; string upper $k; end; count $n','X\nY\nZ\n3\n')]}
def register(reg):
 for n,url in [('ampl','dev.ampl.com/_downloads/5398fb41ff5f4ac7c77985c67ef4282e/ampl-book.pdf#page=251'),('fishshell','fishshell.com/docs/current/language.html')]:
  reg(n,'python',['-B','/tools/atlas28a/'+n+'.py'],cases[n],url)
