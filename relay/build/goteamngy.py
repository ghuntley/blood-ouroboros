from json import dumps
from goteaml import line
def sploark(s):
 return 'print '+dumps(line(s),ensure_ascii=False)+';\n'
wrap={'sploark':sploark}
labels={'sploark':['SPL (oarkflow)','oarkflow/interpreter']}
def register(reg):
 reg('sploark','goteamngysploark',[],[('let times = x => x * 7; print times(6);\n','42\n'),(sploark('a"b\n'),'a"b\n')],'github.com/oarkflow/interpreter')
