import re
def encode(s):
 assert s.strip()==s and '\n' not in s and not re.fullmatch(r'\w+\s*(==|[<>+-])\s*\w+',s)
 return 'q='+s+'\nq=0UT\n'
wrap={'varbar':encode}
labels={'varbar':['Var=Bar','Variable machine with arithmetic and named loops / CPython WASI']}
controls=[('f=n\np=o\ns=f + p\ns=0UT','no'),('x=4\nJ=x - 2\nJ=0UT','2'),('i=0\nloop=i<3\ni=0UT\ni=i+1\nloop=STOP','012'),(encode('mixed 98!'),'mixed 98!')]
bad=['x=STOP','no assignment']
def register(reg):reg('varbar','python',['-B','/tools/spire48632e/main.py'],controls,'esolangs.org/w/index.php?title=Var%3DBar&oldid=109347')
