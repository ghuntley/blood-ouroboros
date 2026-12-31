from json import dumps
from goteaml import line
def goflow(s):
 return 'say '+dumps(line(s),ensure_ascii=False)+'\n'
wrap={'goflow':goflow}
labels={'goflow':['Go-Flow (legacy pure Flow)','JVEngine/Go-Flow + Yaegi']}
def register(reg):
 reg('goflow','goteamengoflow',[],[('let x be 6\nsay x * 7\n','42\n'),(goflow('abc\n'),'abc\n')],'github.com/JVEngine/Go-Flow')
