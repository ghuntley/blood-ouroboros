from json import dumps
from goteaml import line
def oplang(s):
 return '(print '+dumps(line(s),ensure_ascii=False)+')\n'
wrap={'oplang':oplang}
labels={'oplang':['OP','sty00A4/oplang']}
def register(reg):
 reg('oplang','goteameqoplang',[],[('(set @a 6)(print (* a 7))','42\n'),(oplang('a"b\nc\n'),'a"b\nc\n')],'github.com/sty00A4/oplang')
