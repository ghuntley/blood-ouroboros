from json import dumps
from goteaml import line
def sparta(s):
 return 'print('+dumps(line(s),ensure_ascii=False)+')\n'
wrap={'sparta':sparta}
labels={'sparta':['Sparta','mkxzy/sparta']}
def register(reg):
 reg('sparta','goteamhrsparta',[],[('print(6*7)\n','42\n'),('x=7\nprint(x)\n','7\n'),(sparta('a"b\nc\n'),'a"b\nc\n')],'github.com/mkxzy/sparta')
