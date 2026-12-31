from goteaml import line
from json import dumps
def seda(s):
 return 'println('+dumps(line(s),ensure_ascii=False)+')\n'
wrap={'seda':seda}
labels={'seda':['Seda','vpaulo/seda']}
def register(reg):
 reg('seda','goteamhqseda',[],[('println(6*7)','42\n'),('println("abc".upper())','ABC\n'),(seda('a"b\nc\n'),'a"b\nc\n')],'github.com/vpaulo/seda')
