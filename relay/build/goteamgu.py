from goteaml import line
from json import dumps
def peace(s):
 return 'print '+dumps(line(s),ensure_ascii=False)+'\n'
wrap={'peace':peace}
labels={'peace':['Peace','pynny3/peace']}
def register(reg):
 reg('peace','goteamgupeace',[],[('set x = 6 : type integer\nprint (* x 7)','42\n'),('print (+ 36 6)','42\n'),(peace('a"b\nc{d}\n'),'a"b\nc{d}\n')],'github.com/pynny3/peace')
