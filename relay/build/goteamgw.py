from goteaml import line
def turtlenm(s):
 t=line(s)
 assert '~QQ6v~' not in t
 q=chr(92)
 t=t.replace(q,q*2).replace("'",q+"'").replace('"','~QQ6v~').replace('{',q+'{').replace('\n',q+'n')
 return "show '"+t+"' at replace['~QQ6v~', change 34 to char] .\n"
def vinex(s):
 t=line(s)
 assert '"' not in t
 return 'return "'+t+'"\n'
wrap={'vinex':vinex}
labels={'vinex':['Vine Lang','xiaoxustudio/vine-lang-go']}
def register(reg):
 reg('vinex','goteamgwvinex',[],[('a = 6\na*7\n','42\n'),('return "abc"+"def"\n','abcdef\n'),(vinex('a\\b\n'),'a\\b\n')],'github.com/xiaoxustudio/vine-lang-go')
