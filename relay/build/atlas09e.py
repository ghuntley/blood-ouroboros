def atob(s):
 assert s.isascii() and s.endswith('\n') and not set('#=\n\r').intersection(s[:-1])
 assert not s.startswith(('(return)','(start)','(end)'))
 return '(once)='+s
wrap={'atob':atob}
labels={'atob':['A=B','A=B ordered rewriting / CPython WASI']}
tests=[('(once)=abacbcab\na=A\nb=B\nc=C\n','ABACBCAB\n'),('(once)=abc\n(start)a=(end)A\n(end)A=(start)Z\n','Zbc\n'),('(once)=001\n00=0\n01=(return)yes\n','yes\n'),('(once)=banana\nna=R# remove pairs\n','baRR\n')]
def register(reg):
 reg('atob','python',['-B','/tools/atlas09e/atob.py'],tests,'esolangs.org/wiki/A%3DB')
