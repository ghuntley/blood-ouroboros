import re
def enc(s):
 assert re.fullmatch('[^()=;$#\\s]+',s)
 return 'payload='+s+';job=payload;job'
wrap={'trep19':enc}
labels={'trep19':['Trep','Ordered outside-in binary term rewriting / CPython WASI']}
controls=[('(a b) = (c (d d));(c $x)=($x q);(c (a b))','(((d d) q) q)'),('((K $x) $y)=$x;((K yes) no)','yes'),('(dup $x)=($x $x);(dup a)','(a a)'),(enc('thing'),'thing')]
reject='(a $x)=$y;(a b)'
def register(reg):reg('trep19','python',['-B','/tools/ivy50619b/main.py'],controls,'esolangs.org/w/index.php?title=Trep&oldid=87605')
