from goteaml import line
from json import dumps
def vire(s):
 t=line(s)
 assert chr(10) not in t and chr(9) not in t
 return 'data = '+dumps(t,ensure_ascii=False)+'\nprint(data)\n'
wrap={'vire':vire}
labels={'vire':['Vire','Zephyr424/vire']}
def register(reg):
 p='data = '+dumps('{"answer":42}')+'\nv = syscall(200, data, "answer")\nprint(v)\n'
 reg('vire','goteamecvire',[],[(p,'42\n'),(vire('abc\n'),'abc\n')],'github.com/Zephyr424/vire')
