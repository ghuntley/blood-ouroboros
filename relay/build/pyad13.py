from json import dumps
def apurva(s):
 assert s.endswith('\n')
 t=dumps(s[:-1],ensure_ascii=False).replace('{','\\{').replace('}','\\}')
 return 'fn main() uses io { print('+t+') }\nmain()\n'
wrap={'apurva':apurva}
labels={'apurva':['Apurva','imHBpatel/apurva']}
def register(reg):
 reg('apurva','python',['-B','/tools/pyad13/run.py'],[('fn main() uses io { print(6*7) }\nmain()','42\n'),('fn main() uses io { let n = 7\nprint("N={n}") }\nmain()','N=7\n'),(apurva('a"b\n{x}\n'),'a"b\n{x}\n')],'github.com/imHBpatel/apurva')
