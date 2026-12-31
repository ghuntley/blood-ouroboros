from goteaml import line
from json import dumps
def njlang(s):
 return 'print('+dumps(line(s),ensure_ascii=False).replace(chr(39),chr(92)+"x27")+')\n'
wrap={'njlang':njlang}
labels={'njlang':['NJ','coyove/nj']}
def register(reg):
 reg('njlang','goteamhnnjlang',[],[('print(6*7)', '42\n'),('print(2+3)', '5\n'),(njlang('a"b\nc\n'),'a"b\nc\n')],'github.com/coyove/nj')
