from goteaml import line
from json import dumps
def victoria(s):
 assert s.isascii() and "$" + "{" not in s
 return 'print('+dumps(line(s),ensure_ascii=False)+')\n'
wrap={'victoria':victoria}
labels={'victoria':['Victoria','theawakener0/VictoriaLang']}
def register(reg):
 reg('victoria','goteamhpvictoria',[],[('print(6*7)', '42\n'),('print("x${2+3}")', 'x5\n'),(victoria('a"b\nc\n'),'a"b\nc\n')],'github.com/theawakener0/VictoriaLang')
