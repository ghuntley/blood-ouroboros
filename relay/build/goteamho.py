from goteaml import line
from json import dumps
def plasma(s):
 return 'println('+dumps(line(s),ensure_ascii=False)+')\n'
wrap={'plasma':plasma}
labels={'plasma':['Plasma','shoriwe/plasma']}
def register(reg):
 reg('plasma','goteamhoplasma',[],[('print(6*7)', '42'),('println(2+3)', '5\n'),(plasma('a"b\nc\n'),'a"b\nc\n')],'github.com/shoriwe/plasma')
