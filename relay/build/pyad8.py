from json import dumps
def bomba(s):
 assert s.endswith('\n')
 return 'print('+dumps(s[:-1],ensure_ascii=False).replace('{','{{').replace('}','}}')+')\n'
wrap={'bomba':bomba}
labels={'bomba':['Bomba','remcoeijsackers/bomba']}
def register(reg):
 reg('bomba','python',['-B','/tools/pyad8/run.py'],[('fn mul(x, y) { return x * y }\nprint(mul(6,7))','42\n'),('let name = "Ada"\nprint("Hi {name}")','Hi Ada\n'),(bomba('a"b\n{c}\n'),'a"b\n{c}\n')],'github.com/remcoeijsackers/bomba')
